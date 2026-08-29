"""Parse legal contract PDFs using Gemini."""
import json
import fitz
from typing import Dict, Any, List
import vertexai
from vertexai.generative_models import GenerativeModel
from app.config import get_settings

import os

settings = get_settings()
if settings.google_application_credentials and os.path.exists(settings.google_application_credentials):
    os.environ["GOOGLE_APPLICATION_CREDENTIALS"] = settings.google_application_credentials

if settings.google_cloud_project:
    vertexai.init(project=settings.google_cloud_project, location=settings.google_cloud_location)
    MODEL = GenerativeModel(settings.gemini_model)
else:
    MODEL = None

EXTRACTION_PROMPT = """You are an expert autonomous legal contract analyst.
Read the following legal contract and extract ALL clauses into structured format.

For EACH clause, extract:
- clause_number: sequential integer
- heading: the clause title/heading
- category: one of ["indemnity", "termination", "liability", "payment", "confidentiality", "intellectual_property", "governing_law", "force_majeure", "warranty", "limitation", "other"]
- text: the full clause text (summarized to 2-3 sentences if very long)
- risk_level: one of ["critical", "high", "medium", "low"] based on potential legal/financial exposure
- obligations: array of specific obligations imposed
- deadlines: array of any deadlines or timeframes mentioned (e.g., "30 days prior notice", "annual renewal on Dec 31")
- party_responsible: which party is primarily responsible
- financial_impact_usd: estimated financial impact in USD (0 if not quantifiable)
- confidence_score: float between 0.0 and 1.0 representing your confidence in accurately interpreting the clause nuances and legal scope
- requires_review: boolean, true if the clause contains ambiguous legal phrasing, unusual liability caps, or confidence_score < 0.75
- review_reason: brief string explaining why review is recommended (or empty if clear)

Also extract overall risks:
- risk_type: type of risk (e.g. "Auto-Renewal Lock-in", "Uncapped Indemnity", "Unbalanced Termination")
- severity: critical/high/medium/low
- description: brief description
- affected_clauses: which clause numbers this risk relates to
- mitigation: suggested mitigation strategy

Return valid JSON:
{
  "clauses": [...],
  "risks": [...]
}

Contract text:
"""

def extract_text_from_pdf(pdf_bytes: bytes) -> str:
    doc = fitz.open(stream=pdf_bytes, filetype="pdf")
    text = ""
    for page in doc:
        text += page.get_text()
    doc.close()
    return text

def clean_json(text: str) -> str:
    text = text.strip()
    if text.startswith("```json"): text = text[7:]
    if text.startswith("```"): text = text[3:]
    if text.endswith("```"): text = text[:-3]
    return text.strip()

def parse_contract(pdf_bytes: bytes) -> Dict[str, Any]:
    if MODEL is None:
        raise RuntimeError("Vertex AI not initialized. Please configure GOOGLE_CLOUD_PROJECT.")
    text = extract_text_from_pdf(pdf_bytes)
    max_chars = 150000
    if len(text) > max_chars:
        text = text[:max_chars] + "\n\n[Document truncated]"
    response = MODEL.generate_content(
        EXTRACTION_PROMPT + text + "\n",
        generation_config={"temperature": 0.1, "max_output_tokens": 8192, "response_mime_type": "application/json"}
    )
    data = json.loads(clean_json(response.text))
    if "clauses" not in data: data["clauses"] = []
    if "risks" not in data: data["risks"] = []
    for i, c in enumerate(data["clauses"], 1):
        c["clause_number"] = i
        if "confidence_score" not in c:
            c["confidence_score"] = 0.95
        if "requires_review" not in c:
            c["requires_review"] = c.get("risk_level") == "critical" or c.get("confidence_score", 1.0) < 0.75
        if "review_reason" not in c:
            c["review_reason"] = "Critical risk flag" if c.get("risk_level") == "critical" else ""
    return data

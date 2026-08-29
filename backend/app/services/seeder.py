"""Seed baseline enterprise contract portfolio for benchmark comparisons."""
import uuid
from uuid import UUID
from app.services import clickhouse_client

BASELINE_CONTRACTS = [
    {
        "id": str(uuid.uuid4()),
        "name": "Acme SaaS Master Agreement",
        "document_title": "Master Software-as-a-Service Agreement 2025",
        "risk_score": 3,
        "status": "completed",
        "clauses": [
            {
                "clause_number": 1,
                "heading": "Subscription Scope & License Grant",
                "category": "intellectual_property",
                "text": "Vendor grants Customer a non-exclusive, non-transferable license to access the SaaS platform.",
                "risk_level": "low",
                "obligations": ["Comply with acceptable use policy"],
                "deadlines": [],
                "party_responsible": "Customer",
                "financial_impact_usd": 0.0,
                "confidence_score": 0.98,
                "requires_review": False,
                "review_reason": ""
            },
            {
                "clause_number": 2,
                "heading": "Limitation of Liability",
                "category": "limitation",
                "text": "Aggregate liability for either party arising under this Agreement shall not exceed $50,000.",
                "risk_level": "low",
                "obligations": ["Maintain reciprocal liability ceiling"],
                "deadlines": [],
                "party_responsible": "Mutual",
                "financial_impact_usd": 50000.0,
                "confidence_score": 0.96,
                "requires_review": False,
                "review_reason": ""
            },
            {
                "clause_number": 3,
                "heading": "Term & Non-Renewal Notice",
                "category": "termination",
                "text": "Agreement renews annually unless either party provides 30 days prior written notice.",
                "risk_level": "medium",
                "obligations": ["Issue written non-renewal notice"],
                "deadlines": ["30 days prior written notice"],
                "party_responsible": "Mutual",
                "financial_impact_usd": 0.0,
                "confidence_score": 0.94,
                "requires_review": False,
                "review_reason": ""
            }
        ],
        "risks": [
            {
                "risk_type": "Standard Notice Window",
                "severity": "medium",
                "description": "Standard 30-day notice window required before annual renewal.",
                "affected_clauses": [3],
                "mitigation": "Set calendar reminders 45 days in advance."
            }
        ]
    },
    {
        "id": str(uuid.uuid4()),
        "name": "Global Tech Mutual NDA",
        "document_title": "Bilateral Confidentiality & Non-Disclosure Agreement",
        "risk_score": 2,
        "status": "completed",
        "clauses": [
            {
                "clause_number": 1,
                "heading": "Confidential Information Protection",
                "category": "confidentiality",
                "text": "Recipient agrees to hold Discloser's Proprietary Information in strict confidence for 3 years.",
                "risk_level": "low",
                "obligations": ["Maintain standard of care", "Return or destroy confidential data"],
                "deadlines": ["3 years post termination"],
                "party_responsible": "Mutual",
                "financial_impact_usd": 25000.0,
                "confidence_score": 0.99,
                "requires_review": False,
                "review_reason": ""
            },
            {
                "clause_number": 2,
                "heading": "Exclusions from Confidentiality",
                "category": "confidentiality",
                "text": "Obligations do not apply to information publicly known or independently developed.",
                "risk_level": "low",
                "obligations": [],
                "deadlines": [],
                "party_responsible": "None",
                "financial_impact_usd": 0.0,
                "confidence_score": 0.97,
                "requires_review": False,
                "review_reason": ""
            }
        ],
        "risks": []
    },
    {
        "id": str(uuid.uuid4()),
        "name": "Cloud Infrastructure SLA 2025",
        "document_title": "Enterprise Cloud Hosting & Service Level Agreement",
        "risk_score": 4,
        "status": "completed",
        "clauses": [
            {
                "clause_number": 1,
                "heading": "Service Uptime Guarantee (99.9%)",
                "category": "warranty",
                "text": "Provider warrants 99.9% monthly uptime, with 10% service credits for outages exceeding 1 hour.",
                "risk_level": "low",
                "obligations": ["Calculate service credits within 30 days"],
                "deadlines": ["30 days to claim credit"],
                "party_responsible": "Provider",
                "financial_impact_usd": 15000.0,
                "confidence_score": 0.95,
                "requires_review": False,
                "review_reason": ""
            },
            {
                "clause_number": 2,
                "heading": "Indemnification & Breach Cap",
                "category": "indemnity",
                "text": "Provider will defend Customer against IP infringement claims up to a cap of $75,000.",
                "risk_level": "medium",
                "obligations": ["Prompt notice of claim", "Sole control of defense"],
                "deadlines": ["10 business days notice"],
                "party_responsible": "Provider",
                "financial_impact_usd": 75000.0,
                "confidence_score": 0.92,
                "requires_review": False,
                "review_reason": ""
            }
        ],
        "risks": [
            {
                "risk_type": "Indemnity Cap Constraint",
                "severity": "medium",
                "description": "Provider IP indemnity capped at $75,000 rather than full consequential loss.",
                "affected_clauses": [2],
                "mitigation": "Ensure cyber liability policy covers third-party excess."
            }
        ]
    }
]

def seed_portfolio_if_empty():
    """Seeds baseline contracts if table is empty so benchmarks are populated."""
    client = clickhouse_client.get_client()
    res = client.query("SELECT count() FROM contracts")
    count = res.result_rows[0][0] if res.result_rows else 0
    if count > 0:
        return False
    
    print("Seeding baseline portfolio in ClickHouse...")
    for c in BASELINE_CONTRACTS:
        cid = UUID(c["id"])
        client.query(
            "INSERT INTO contracts (id, name, document_title, total_clauses, risk_score, status) VALUES (%(id)s, %(name)s, %(title)s, %(tc)s, %(rs)s, %(status)s)",
            parameters={
                "id": str(cid),
                "name": c["name"],
                "title": c["document_title"],
                "tc": len(c["clauses"]),
                "rs": c["risk_score"],
                "status": c["status"]
            }
        )
        clickhouse_client.insert_clauses(cid, c["clauses"])
        if c["risks"]:
            clickhouse_client.insert_risks(cid, c["risks"])
            
    print(f"Successfully seeded {len(BASELINE_CONTRACTS)} baseline contracts.")
    return True

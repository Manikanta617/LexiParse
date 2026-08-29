"""Pydantic models."""
from typing import List, Optional, Dict, Any
from pydantic import BaseModel, Field
from uuid import UUID
from datetime import datetime

class ContractCreate(BaseModel):
    name: str = Field(..., min_length=1, max_length=200)
    document_title: str = Field(..., min_length=1, max_length=300)

class ContractResponse(BaseModel):
    id: UUID
    name: str
    document_title: str
    created_at: datetime
    total_clauses: int = 0
    risk_score: int = 0
    status: str = "queued" # queued, processing, needs_review, completed, failed
    needs_review_count: int = 0
    processing_error: Optional[str] = None

class ClauseData(BaseModel):
    clause_number: int
    heading: str
    category: str
    text: str
    risk_level: str
    obligations: List[str] = []
    deadlines: List[str] = []
    party_responsible: str = ""
    financial_impact_usd: float = 0.0
    confidence_score: float = 1.0
    requires_review: bool = False
    review_reason: str = ""

class RiskItem(BaseModel):
    risk_type: str
    severity: str
    description: str
    affected_clauses: List[int] = []
    mitigation: str = ""

class ProactiveAlert(BaseModel):
    id: Optional[UUID] = None
    contract_id: UUID
    alert_type: str # deadline_approaching, auto_renewal_lockin, liability_anomaly, low_confidence_clause
    severity: str # critical, high, warning, info
    title: str
    message: str
    action_recommendation: str
    created_at: Optional[datetime] = None

class QueryRequest(BaseModel):
    question: str = Field(..., min_length=3, max_length=500)

class QueryResponse(BaseModel):
    answer: str
    sql_query: Optional[str] = None
    data: Optional[List[Dict[str, Any]]] = None

class UploadResponse(BaseModel):
    contract_id: UUID
    job_id: str
    status: str
    message: str
    async_action_triggered: bool = True

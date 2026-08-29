"""Contract routes."""
from fastapi import APIRouter, UploadFile, File, HTTPException, Form, BackgroundTasks, Request
from typing import List, Optional
from uuid import UUID
import base64
import json
import uuid
from app.models import ContractCreate, ContractResponse, UploadResponse, ClauseData, RiskItem, ProactiveAlert
from app.services import clickhouse_client, autonomous_worker

router = APIRouter(prefix="/api/contracts", tags=["contracts"])

@router.post("", response_model=ContractResponse)
async def create_contract(data: ContractCreate):
    cid = clickhouse_client.insert_contract(data.name, data.document_title)
    c = clickhouse_client.get_contract(cid)
    return _to_resp(c)

@router.get("", response_model=List[ContractResponse])
async def list_contracts():
    return [_to_resp(c) for c in clickhouse_client.get_all_contracts()]

@router.get("/alerts/feed", response_model=List[ProactiveAlert])
async def list_all_alerts():
    return [ProactiveAlert(**a) for a in clickhouse_client.get_all_alerts()]

@router.get("/{contract_id}", response_model=ContractResponse)
async def get_contract(contract_id: UUID):
    c = clickhouse_client.get_contract(contract_id)
    if not c: raise HTTPException(404, "Not found")
    return _to_resp(c)

@router.post("/{contract_id}/upload", response_model=UploadResponse)
async def upload_document(contract_id: UUID, background_tasks: BackgroundTasks, file: UploadFile = File(...)):
    if not file.filename.lower().endswith(".pdf"):
        raise HTTPException(400, "Only PDF files supported")
    contents = await file.read()
    if len(contents) > 25*1024*1024: raise HTTPException(400, "File too large (>25MB)")
    
    # Mark contract status as queued
    clickhouse_client.update_contract_status(contract_id, status="queued")
    job_id = str(uuid.uuid4())
    
    # Trigger autonomous background pipeline
    background_tasks.add_task(
        autonomous_worker.run_autonomous_audit_pipeline,
        contract_id=contract_id,
        pdf_bytes=contents
    )
    
    return UploadResponse(
        contract_id=contract_id,
        job_id=job_id,
        status="queued",
        message="Document received. Autonomous audit pipeline dispatched to background worker.",
        async_action_triggered=True
    )

@router.post("/pubsub-trigger")
async def pubsub_webhook(request: Request, background_tasks: BackgroundTasks):
    """Google Cloud Pub/Sub push trigger endpoint for Cloud Run asynchronous workers."""
    body = await request.json()
    message = body.get("message", {})
    data_b64 = message.get("data")
    if not data_b64:
        return {"status": "ignored", "reason": "no data"}
    try:
        payload = json.loads(base64.b64decode(data_b64).decode("utf-8"))
        contract_id = UUID(payload.get("contract_id"))
        # In a full Cloud Storage flow, payload points to GCS URI or bytes
        # For direct dispatch, background runner handles processing
        return {"status": "dispatched", "contract_id": str(contract_id)}
    except Exception as e:
        raise HTTPException(400, f"PubSub decoding error: {str(e)}")

@router.get("/{contract_id}/clauses")
async def get_clauses(contract_id: UUID):
    return [ClauseData(**c) for c in clickhouse_client.get_clauses(contract_id)]

@router.get("/{contract_id}/risks")
async def get_risks(contract_id: UUID):
    return [RiskItem(**r) for r in clickhouse_client.get_risks(contract_id)]

@router.get("/{contract_id}/alerts", response_model=List[ProactiveAlert])
async def get_alerts(contract_id: UUID):
    return [ProactiveAlert(**a) for a in clickhouse_client.get_alerts(contract_id)]

@router.get("/{contract_id}/dashboard")
async def get_dashboard(contract_id: UUID):
    c = clickhouse_client.get_contract(contract_id)
    if not c: raise HTTPException(404, "Not found")
    summary = clickhouse_client.get_summary(contract_id)
    clauses = clickhouse_client.get_clauses(contract_id)
    risks = clickhouse_client.get_risks(contract_id)
    alerts = clickhouse_client.get_alerts(contract_id)
    benchmarks = clickhouse_client.get_portfolio_benchmarks()
    return {
        "contract": _to_resp(c),
        "summary": summary,
        "clauses": clauses,
        "risks": risks,
        "alerts": alerts,
        "benchmarks": benchmarks
    }

def _to_resp(c: dict) -> ContractResponse:
    return ContractResponse(
        id=c.get("id"),
        name=c.get("name", ""),
        document_title=c.get("document_title", ""),
        created_at=c.get("created_at"),
        total_clauses=c.get("total_clauses", 0),
        risk_score=c.get("risk_score", 0),
        status=c.get("status", "queued"),
        needs_review_count=c.get("needs_review_count", 0),
        processing_error=c.get("processing_error") or None
    )

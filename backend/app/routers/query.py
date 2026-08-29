"""Query routes."""
from fastapi import APIRouter, HTTPException
from uuid import UUID
from app.models import QueryRequest, QueryResponse
from app.services.adk_agent import run_query_async

router = APIRouter(prefix="/api/query", tags=["query"])

@router.post("/{contract_id}", response_model=QueryResponse)
async def query_contract(contract_id: UUID, req: QueryRequest):
    try:
        r = await run_query_async(req.question, str(contract_id))
        return QueryResponse(answer=r["answer"], sql_query=r.get("sql_query"), data=r.get("data"))
    except Exception as e:
        raise HTTPException(500, f"Agent error: {str(e)}")

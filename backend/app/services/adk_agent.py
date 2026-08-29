import json
import logging
import uuid
from typing import List, Dict, Any, Optional
from uuid import UUID
from google.adk.agents import Agent
from google.adk.tools import FunctionTool
from google.adk.runners import Runner
from google.adk.sessions import InMemorySessionService
from google.adk.artifacts import InMemoryArtifactService
from google.genai import types
import os
import asyncio
from app.services import clickhouse_client
from app.config import get_settings

logger = logging.getLogger("lexiparse.adk_agent")
settings = get_settings()

if settings.google_application_credentials and os.path.exists(settings.google_application_credentials):
    os.environ["GOOGLE_APPLICATION_CREDENTIALS"] = settings.google_application_credentials

if settings.google_cloud_project:
    os.environ["GOOGLE_GENAI_USE_VERTEXAI"] = "true"
    os.environ["GOOGLE_CLOUD_PROJECT"] = settings.google_cloud_project
    os.environ["GOOGLE_CLOUD_LOCATION"] = settings.google_cloud_location

SCHEMA = """
ClickHouse Tables available:
- contracts (id, name, document_title, total_clauses, risk_score, status, needs_review_count)
- clauses (contract_id, clause_number, heading, category, text, risk_level, obligations, deadlines, party_responsible, financial_impact_usd, confidence_score, requires_review, review_reason)
- risk_items (contract_id, risk_type, severity, description, affected_clauses, mitigation)
- proactive_alerts (id, contract_id, alert_type, severity, title, message, action_recommendation, created_at)
- contract_summary (contract_id, total_clauses, critical_risks, high_risks, medium_risks, low_risks, review_required_clauses, avg_confidence, total_financial_exposure, clauses_with_deadlines)
"""

_last_tool_call: Dict[str, str] = {}

def query_ch(sql: str) -> str:
    """Execute a read-only SQL query against ClickHouse database."""
    try:
        _last_tool_call["current"] = sql.strip()
        results = clickhouse_client.execute_query(sql)
        return json.dumps(results, default=str, indent=2)
    except Exception as e:
        return json.dumps({"error": str(e)})

def get_contract_context(contract_id: str) -> str:
    """Fetch complete metadata, summary metrics, and active proactive alerts for a specific contract."""
    try:
        _last_tool_call["current"] = f"SELECT * FROM contracts JOIN contract_summary USING (id) WHERE id = '{contract_id}'"
        cid = UUID(contract_id)
        c = clickhouse_client.get_contract(cid)
        s = clickhouse_client.get_summary(cid)
        alerts = clickhouse_client.get_alerts(cid)
        return json.dumps({"contract": c, "summary": s, "proactive_alerts": alerts}, default=str, indent=2)
    except Exception as e:
        return json.dumps({"error": str(e)})

def get_portfolio_benchmarks() -> str:
    """Fetch portfolio-wide liability and clause distribution statistics to benchmark individual contracts."""
    try:
        _last_tool_call["current"] = "SELECT count() AS total_contracts, avg(total_financial_exposure) AS avg_exposure, max(total_financial_exposure) AS max_exposure FROM contract_summary"
        benchmarks = clickhouse_client.get_portfolio_benchmarks()
        return json.dumps(benchmarks, default=str, indent=2)
    except Exception as e:
        return json.dumps({"error": str(e)})

# ADK Function Tools
query_tool = FunctionTool(query_ch)
ctx_tool = FunctionTool(get_contract_context)
benchmarks_tool = FunctionTool(get_portfolio_benchmarks)

agent = Agent(
    model=settings.gemini_model,
    name="autonomous_legal_auditor",
    instruction=(
        "You are an autonomous legal contract auditor and analyst under the Taskmaster track. "
        f"{SCHEMA} "
        "Always use query_ch, get_contract_context, or get_portfolio_benchmarks to retrieve accurate empirical data from ClickHouse. "
        "Provide direct, actionable counsel on auto-renewal traps, indemnity exposures, and low-confidence clause nuances."
    ),
    tools=[query_tool, ctx_tool, benchmarks_tool],
)

_session_svc = InMemorySessionService()
_artifact_svc = InMemoryArtifactService()

async def run_query_async(question: str, contract_id: Optional[str] = None) -> Dict[str, Any]:
    """Runs a query asynchronously through the Google ADK Agent with SQL tool-calling transparency."""
    sid = f"sess_{contract_id or 'global'}_{uuid.uuid4().hex[:8]}"
    _last_tool_call["current"] = ""
    await _session_svc.create_session(app_name="lexiparse", user_id="user", session_id=sid)
    runner = Runner(agent=agent, app_name="lexiparse", session_service=_session_svc, artifact_service=_artifact_svc)
    content = f"[Target Contract ID: {contract_id}] {question}" if contract_id else question
    
    final_answer = ""
    sql_executed = None
    
    async for event in runner.run_async(user_id="user", session_id=sid, new_message=types.Content(role="user", parts=[types.Part(text=content)])):
        if event.content and event.content.parts:
            for part in event.content.parts:
                fn_call = getattr(part, "function_call", None)
                if fn_call and getattr(fn_call, "name", "") == "query_ch":
                    args = getattr(fn_call, "args", {})
                    if isinstance(args, dict) and "sql" in args:
                        sql_executed = args["sql"]
        if event.is_final_response():
            if event.content and event.content.parts:
                final_answer = event.content.parts[0].text
                
    if not sql_executed and _last_tool_call.get("current"):
        sql_executed = _last_tool_call["current"]
        
    return {"answer": final_answer, "sql_query": sql_executed, "data": None}

def run_query(question: str, contract_id: Optional[str] = None) -> Dict[str, Any]:
    """Synchronous wrapper for ADK Agent execution."""
    try:
        loop = asyncio.get_event_loop()
        if loop.is_running():
            import concurrent.futures
            with concurrent.futures.ThreadPoolExecutor() as pool:
                return pool.submit(asyncio.run, run_query_async(question, contract_id)).result()
        return loop.run_until_complete(run_query_async(question, contract_id))
    except Exception as e:
        logger.error(f"ADK Agent query failed: {e}")
        return {"answer": f"Agent query error: {str(e)}", "sql_query": None, "data": None}

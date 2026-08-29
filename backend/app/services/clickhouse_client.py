"""ClickHouse client."""
import uuid
from typing import List, Dict, Any, Optional
from uuid import UUID
import clickhouse_connect
from clickhouse_connect.driver.client import Client
from app.config import get_settings

import threading

_settings = get_settings()
_local = threading.local()

def get_client() -> Client:
    """Thread-safe ClickHouse client provider to avoid concurrent session conflicts."""
    if not hasattr(_local, "client") or _local.client is None:
        _local.client = clickhouse_connect.get_client(
            host=_settings.clickhouse_host, port=_settings.clickhouse_port,
            username=_settings.clickhouse_username, password=_settings.clickhouse_password,
            database=_settings.clickhouse_database, secure=True
        )
    return _local.client

def init_db():
    """Ensure required tables exist."""
    client = get_client()
    client.query("""
    CREATE TABLE IF NOT EXISTS contracts (
        id UUID DEFAULT generateUUIDv4(),
        name String,
        document_title String,
        created_at DateTime DEFAULT now(),
        total_clauses UInt32 DEFAULT 0,
        risk_score UInt8 DEFAULT 0,
        status String DEFAULT 'queued',
        needs_review_count UInt32 DEFAULT 0,
        processing_error String DEFAULT ''
    ) ENGINE = MergeTree() ORDER BY id;
    """)
    client.query("""
    CREATE TABLE IF NOT EXISTS clauses (
        contract_id UUID,
        clause_number UInt32,
        heading String,
        category String,
        text String,
        risk_level String,
        obligations Array(String),
        deadlines Array(String),
        party_responsible String,
        financial_impact_usd Float32 DEFAULT 0,
        confidence_score Float32 DEFAULT 1.0,
        requires_review UInt8 DEFAULT 0,
        review_reason String DEFAULT '',
        created_at DateTime DEFAULT now()
    ) ENGINE = MergeTree() ORDER BY (contract_id, clause_number);
    """)
    client.query("""
    CREATE TABLE IF NOT EXISTS risk_items (
        contract_id UUID,
        risk_type String,
        severity String,
        description String,
        affected_clauses Array(UInt32),
        mitigation String,
        created_at DateTime DEFAULT now()
    ) ENGINE = MergeTree() ORDER BY (contract_id, risk_type);
    """)
    client.query("""
    CREATE TABLE IF NOT EXISTS proactive_alerts (
        id UUID DEFAULT generateUUIDv4(),
        contract_id UUID,
        alert_type String,
        severity String,
        title String,
        message String,
        action_recommendation String,
        created_at DateTime DEFAULT now()
    ) ENGINE = MergeTree() ORDER BY (contract_id, created_at);
    """)

def insert_contract(name: str, document_title: str) -> UUID:
    project_id = uuid.uuid4()
    client = get_client()
    client.query(
        "INSERT INTO contracts (id, name, document_title, status) VALUES (%(id)s, %(name)s, %(title)s, 'queued')",
        parameters={"id": str(project_id), "name": name, "title": document_title}
    )
    return project_id

def get_contract(contract_id: UUID) -> Optional[Dict[str, Any]]:
    client = get_client()
    result = client.query("SELECT * FROM contracts WHERE id = %(id)s", parameters={"id": str(contract_id)})
    if not result.result_rows: return None
    return dict(zip(result.column_names, result.result_rows[0]))

def get_all_contracts() -> List[Dict[str, Any]]:
    client = get_client()
    result = client.query("SELECT * FROM contracts ORDER BY created_at DESC")
    return [dict(zip(result.column_names, row)) for row in result.result_rows]

def update_contract_status(contract_id: UUID, status: str, error: str = "", needs_review_count: int = 0):
    client = get_client()
    try:
        client.query(
            "ALTER TABLE contracts UPDATE status = %(status)s, processing_error = %(err)s, needs_review_count = %(nrc)s WHERE id = %(id)s SETTINGS mutations_sync = 1",
            parameters={"status": status, "err": error, "nrc": needs_review_count, "id": str(contract_id)}
        )
    except Exception:
        client.query(
            "ALTER TABLE contracts UPDATE status = %(status)s, processing_error = %(err)s, needs_review_count = %(nrc)s WHERE id = %(id)s",
            parameters={"status": status, "err": error, "nrc": needs_review_count, "id": str(contract_id)}
        )

def insert_clauses(contract_id: UUID, clauses: List[Dict[str, Any]]):
    client = get_client()
    rows = []
    for c in clauses:
        rows.append([
            str(contract_id), c.get("clause_number", 0), c.get("heading", ""),
            c.get("category", ""), c.get("text", ""), c.get("risk_level", "low"),
            c.get("obligations", []), c.get("deadlines", []),
            c.get("party_responsible", ""), float(c.get("financial_impact_usd", 0)),
            float(c.get("confidence_score", 1.0)), 1 if c.get("requires_review") else 0,
            c.get("review_reason", "")
        ])
    client.insert("clauses", rows, column_names=[
        "contract_id", "clause_number", "heading", "category", "text", "risk_level",
        "obligations", "deadlines", "party_responsible", "financial_impact_usd",
        "confidence_score", "requires_review", "review_reason"
    ])

def insert_risks(contract_id: UUID, risks: List[Dict[str, Any]]):
    client = get_client()
    rows = []
    for r in risks:
        rows.append([
            str(contract_id), r.get("risk_type", ""), r.get("severity", "low"),
            r.get("description", ""), r.get("affected_clauses", []), r.get("mitigation", "")
        ])
    client.insert("risk_items", rows, column_names=[
        "contract_id", "risk_type", "severity", "description", "affected_clauses", "mitigation"
    ])

def insert_alerts(contract_id: UUID, alerts: List[Dict[str, Any]]):
    client = get_client()
    rows = []
    for a in alerts:
        alert_id = a.get("id") or str(uuid.uuid4())
        rows.append([
            alert_id, str(contract_id), a.get("alert_type", "general"),
            a.get("severity", "info"), a.get("title", ""),
            a.get("message", ""), a.get("action_recommendation", "")
        ])
    client.insert("proactive_alerts", rows, column_names=[
        "id", "contract_id", "alert_type", "severity", "title", "message", "action_recommendation"
    ])

def get_alerts(contract_id: UUID) -> List[Dict[str, Any]]:
    client = get_client()
    result = client.query("SELECT * FROM proactive_alerts WHERE contract_id = %(id)s ORDER BY created_at DESC", parameters={"id": str(contract_id)})
    return [dict(zip(result.column_names, row)) for row in result.result_rows]

def get_all_alerts() -> List[Dict[str, Any]]:
    client = get_client()
    result = client.query("SELECT * FROM proactive_alerts ORDER BY created_at DESC LIMIT 50")
    return [dict(zip(result.column_names, row)) for row in result.result_rows]

def get_clauses(contract_id: UUID) -> List[Dict[str, Any]]:
    client = get_client()
    result = client.query("SELECT * FROM clauses WHERE contract_id = %(id)s ORDER BY clause_number", parameters={"id": str(contract_id)})
    return [dict(zip(result.column_names, row)) for row in result.result_rows]

def get_risks(contract_id: UUID) -> List[Dict[str, Any]]:
    client = get_client()
    result = client.query("SELECT * FROM risk_items WHERE contract_id = %(id)s", parameters={"id": str(contract_id)})
    return [dict(zip(result.column_names, row)) for row in result.result_rows]

def get_summary(contract_id: UUID) -> Optional[Dict[str, Any]]:
    client = get_client()
    result = client.query("""
        SELECT
            contract_id,
            count() as total_clauses,
            countIf(risk_level = 'critical') as critical_risks,
            countIf(risk_level = 'high') as high_risks,
            countIf(risk_level = 'medium') as medium_risks,
            countIf(risk_level = 'low') as low_risks,
            countIf(requires_review = 1) as review_required_clauses,
            avg(confidence_score) as avg_confidence,
            sum(financial_impact_usd) as total_financial_exposure,
            countIf(NOT empty(deadlines)) as clauses_with_deadlines
        FROM clauses
        WHERE contract_id = %(id)s
        GROUP BY contract_id
    """, parameters={"id": str(contract_id)})
    if not result.result_rows: return None
    return dict(zip(result.column_names, result.result_rows[0]))

def get_portfolio_benchmarks() -> Dict[str, Any]:
    client = get_client()
    result = client.query("""
        SELECT
            count(DISTINCT contract_id) as total_contracts,
            avg(financial_impact_usd) as avg_liability,
            max(financial_impact_usd) as max_liability
        FROM clauses
    """)
    if not result.result_rows:
        return {"total_contracts": 0, "avg_liability": 0.0, "max_liability": 0.0}
    return dict(zip(result.column_names, result.result_rows[0]))

def update_contract_stats(contract_id: UUID, total_clauses: int, risk_score: int):
    client = get_client()
    try:
        client.query("ALTER TABLE contracts UPDATE total_clauses = %(tc)s, risk_score = %(rs)s WHERE id = %(id)s SETTINGS mutations_sync = 1",
            parameters={"tc": total_clauses, "rs": risk_score, "id": str(contract_id)})
    except Exception:
        client.query("ALTER TABLE contracts UPDATE total_clauses = %(tc)s, risk_score = %(rs)s WHERE id = %(id)s",
            parameters={"tc": total_clauses, "rs": risk_score, "id": str(contract_id)})

def execute_query(sql: str, parameters: Optional[dict] = None) -> list[dict]:
    """Execute arbitrary read-only query and return list of dicts. Guarded against mutations."""
    clean_sql = sql.strip().upper()
    if not clean_sql.startswith("SELECT") and not clean_sql.startswith("WITH"):
        raise ValueError("Security guard: Only read-only SELECT queries are permitted.")
    client = get_client()
    result = client.query(sql, parameters=parameters)
    cols = result.column_names
    return [dict(zip(cols, row)) for row in result.result_rows]

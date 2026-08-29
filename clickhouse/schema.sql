-- LexiParse ClickHouse Schema (Taskmaster Autonomous Workflow)

CREATE TABLE IF NOT EXISTS contracts (
    id UUID DEFAULT generateUUIDv4(),
    name String,
    document_title String,
    created_at DateTime DEFAULT now(),
    total_clauses UInt32 DEFAULT 0,
    risk_score UInt8 DEFAULT 0,
    status String DEFAULT 'queued', -- queued, processing, needs_review, completed, failed
    needs_review_count UInt32 DEFAULT 0,
    processing_error String DEFAULT ''
) ENGINE = MergeTree() ORDER BY id;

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

CREATE TABLE IF NOT EXISTS risk_items (
    contract_id UUID,
    risk_type String,
    severity String,
    description String,
    affected_clauses Array(UInt32),
    mitigation String,
    created_at DateTime DEFAULT now()
) ENGINE = MergeTree() ORDER BY (contract_id, risk_type);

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

CREATE VIEW IF NOT EXISTS contract_summary AS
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
GROUP BY contract_id;

"""Autonomous background worker for contract auditing and proactive alerting."""
import json
import logging
from typing import Dict, Any, List
from uuid import UUID
import httpx
from app.config import get_settings
from app.services import clickhouse_client, document_parser, audit_logic

logger = logging.getLogger("lexiparse.autonomous_worker")
settings = get_settings()

def run_autonomous_audit_pipeline(contract_id: UUID, pdf_bytes: bytes):
    """
    Autonomous pipeline executed unattended in the background:
    1. Sets status -> processing
    2. Runs Gemini 3.5 Flash extraction
    3. Runs proactive heuristic & portfolio benchmarking audit
    4. Emits proactive alerts (ClickHouse + optional webhook)
    5. Checks confidence scores: routes to needs_review or completed
    """
    logger.info(f"Starting autonomous audit pipeline for contract {contract_id}")
    try:
        clickhouse_client.update_contract_status(contract_id, status="processing")
        
        # 1. Extract clauses & baseline risks via Gemini 3.5 Flash
        parsed = document_parser.parse_contract(pdf_bytes)
        clauses = parsed.get("clauses", [])
        risks = parsed.get("risks", [])
        
        # 2. Persist extracted clauses and base risks
        clickhouse_client.insert_clauses(contract_id, clauses)
        clickhouse_client.insert_risks(contract_id, risks)
        
        # 3. Autonomous Cross-Checking & Proactive Anomaly Detection
        alerts: List[Dict[str, Any]] = []
        low_confidence_count = 0
        
        # Check portfolio benchmarks
        portfolio = clickhouse_client.get_portfolio_benchmarks()
        avg_liability = portfolio.get("avg_liability", 0.0)
        
        for c in clauses:
            if audit_logic.is_low_confidence(c):
                low_confidence_count += 1
                alerts.append({
                    "alert_type": "low_confidence_clause",
                    "severity": "warning",
                    "title": f"Clause {c.get('clause_number')}: Nuance Review Required",
                    "message": f"Gemini 3.5 flagged ambiguity in '{c.get('heading')}': {c.get('review_reason') or 'Complex conditional obligations detected'}.",
                    "action_recommendation": "Manual human review recommended before countersigning."
                })
            
            # Check for auto-renewal traps
            renewal_alerts = audit_logic.detect_renewal_alert(c)
            alerts.extend(renewal_alerts)
            
            # Check for indemnification or liability anomalies
            liability_alert = audit_logic.detect_liability_anomaly(c, avg_liability)
            if liability_alert:
                alerts.append(liability_alert)
                
        # 4. Proactive General Audit Alert if critical risks present
        critical_count = sum(1 for c in clauses if c.get("risk_level") == "critical")
        high_count = sum(1 for c in clauses if c.get("risk_level") == "high")
        
        if critical_count > 0:
            alerts.append({
                "alert_type": "critical_risk_digest",
                "severity": "critical",
                "title": f"Autonomous Audit Summary: {critical_count} Critical Risk Factors",
                "message": f"Autonomous evaluation flagged {critical_count} critical and {high_count} high exposure clauses requiring immediate counsel attention.",
                "action_recommendation": "Review flagged indemnity and termination clauses prior to contract ratification."
            })
            
        if alerts:
            clickhouse_client.insert_alerts(contract_id, alerts)
            # Send proactive webhook if configured
            if settings.alert_webhook_url:
                try:
                    with httpx.Client(timeout=5.0) as client:
                        client.post(settings.alert_webhook_url, json={
                            "contract_id": str(contract_id),
                            "alerts_generated": len(alerts),
                            "alerts": alerts
                        })
                except Exception as ex:
                    logger.warning(f"Failed to post alert webhook: {ex}")

        # 5. Compute overall risk score (0-10)
        score = audit_logic.compute_risk_score(clauses, low_confidence_count)
        clickhouse_client.update_contract_stats(contract_id, len(clauses), score)
        
        # 6. Update Final Status
        if low_confidence_count > 0 or critical_count > 1:
            clickhouse_client.update_contract_status(
                contract_id,
                status="needs_review",
                needs_review_count=low_confidence_count
            )
            logger.info(f"Contract {contract_id} processed -> needs_review ({low_confidence_count} clauses flagged)")
        else:
            clickhouse_client.update_contract_status(
                contract_id,
                status="completed",
                needs_review_count=0
            )
            logger.info(f"Contract {contract_id} processed -> completed autonomously")
            
    except Exception as e:
        logger.error(f"Autonomous audit pipeline failed for {contract_id}: {str(e)}", exc_info=True)
        clickhouse_client.update_contract_status(
            contract_id,
            status="failed",
            error=str(e),
            needs_review_count=0
        )

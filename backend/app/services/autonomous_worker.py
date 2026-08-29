"""Autonomous background worker for contract auditing and proactive alerting."""
import json
import logging
from typing import Dict, Any, List
from uuid import UUID
import httpx
from app.config import get_settings
from app.services import clickhouse_client, document_parser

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
            confidence = float(c.get("confidence_score", 1.0))
            requires_review = c.get("requires_review", False)
            if confidence < 0.75 or requires_review:
                low_confidence_count += 1
                alerts.append({
                    "alert_type": "low_confidence_clause",
                    "severity": "warning",
                    "title": f"Clause {c.get('clause_number')}: Nuance Review Required",
                    "message": f"Gemini 3.5 flagged ambiguity in '{c.get('heading')}': {c.get('review_reason') or 'Complex conditional obligations detected'}.",
                    "action_recommendation": "Manual human review recommended before countersigning."
                })
            
            # Check for auto-renewal traps
            deadlines = c.get("deadlines", [])
            category = c.get("category", "").lower()
            text_lower = c.get("text", "").lower()
            
            if "renewal" in text_lower or "renew" in text_lower or "termination" in category:
                for d in deadlines:
                    alerts.append({
                        "alert_type": "auto_renewal_lockin",
                        "severity": "high",
                        "title": f"Proactive Alert: Auto-Renewal Clause in '{c.get('heading')}'",
                        "message": f"Autonomous audit detected renewal window constraint: '{d}'. Failure to issue notice locks contract into successive terms.",
                        "action_recommendation": f"Schedule calendar reminder for notice deadline ({d}) and verify cancellation terms."
                    })
            
            # Check for indemnification or liability anomalies
            impact = float(c.get("financial_impact_usd", 0.0))
            if category in ["indemnity", "liability"] and (impact > avg_liability * 1.5 if avg_liability > 0 else impact > 50000):
                alerts.append({
                    "alert_type": "liability_anomaly",
                    "severity": "critical",
                    "title": f"High Exposure Detected: {c.get('heading')}",
                    "message": f"Estimated financial exposure (${impact:,.2f}) significantly exceeds portfolio median risk profile.",
                    "action_recommendation": "Renegotiate mutual aggregate liability cap or secure additional indemnification carve-outs."
                })
                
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
        score = min(10, critical_count * 3 + high_count * 2 + (1 if low_confidence_count > 0 else 0))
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

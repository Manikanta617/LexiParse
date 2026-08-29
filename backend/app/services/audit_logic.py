"""Pure business logic for contract risk evaluation, renewal detection, and confidence routing.
Zero I/O, fully unit-testable.
"""
from typing import Dict, Any, List, Optional

def is_low_confidence(clause: Dict[str, Any]) -> bool:
    """Returns True if clause confidence score < 0.75 or explicit review is required."""
    confidence = float(clause.get("confidence_score", 1.0))
    requires_review = bool(clause.get("requires_review", False))
    return confidence < 0.75 or requires_review

def detect_renewal_alert(clause: Dict[str, Any]) -> List[Dict[str, Any]]:
    """Detects automatic renewal constraints and returns alert dicts for each deadline found."""
    deadlines = clause.get("deadlines", [])
    category = str(clause.get("category", "")).lower()
    text_lower = str(clause.get("text", "")).lower()
    heading = clause.get("heading", "Renewal/Termination Clause")
    
    alerts: List[Dict[str, Any]] = []
    if "renewal" in text_lower or "renew" in text_lower or "termination" in category:
        for d in deadlines:
            alerts.append({
                "alert_type": "auto_renewal_lockin",
                "severity": "high",
                "title": f"Proactive Alert: Auto-Renewal Clause in '{heading}'",
                "message": f"Autonomous audit detected renewal window constraint: '{d}'. Failure to issue notice locks contract into successive terms.",
                "action_recommendation": f"Schedule calendar reminder for notice deadline ({d}) and verify cancellation terms."
            })
    return alerts

def detect_liability_anomaly(clause: Dict[str, Any], avg_liability: float = 0.0) -> Optional[Dict[str, Any]]:
    """Returns an alert dict if financial liability exceeds portfolio benchmarks or default fallback threshold."""
    category = str(clause.get("category", "")).lower()
    impact = float(clause.get("financial_impact_usd", 0.0))
    heading = clause.get("heading", "Indemnification & Liability")
    
    is_anomaly = (impact > avg_liability * 1.5) if avg_liability > 0 else (impact > 50000)
    
    if category in ["indemnity", "liability"] and is_anomaly:
        return {
            "alert_type": "liability_anomaly",
            "severity": "critical",
            "title": f"High Exposure Detected: {heading}",
            "message": f"Estimated financial exposure (${impact:,.2f}) significantly exceeds portfolio median risk profile.",
            "action_recommendation": "Renegotiate mutual aggregate liability cap or secure additional indemnification carve-outs."
        }
    return None

def compute_risk_score(clauses: List[Dict[str, Any]], low_confidence_count: int = 0) -> int:
    """Computes overall contract risk score (0-10) based on weighted risk levels and uncertainty."""
    critical_count = sum(1 for c in clauses if c.get("risk_level") == "critical")
    high_count = sum(1 for c in clauses if c.get("risk_level") == "high")
    
    score = critical_count * 3 + high_count * 2 + (1 if low_confidence_count > 0 else 0)
    return min(10, score)

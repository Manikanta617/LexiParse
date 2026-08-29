"""Unit tests for pure audit logic (Zero I/O, CI-safe)."""
import pytest
import sys
import os

# Add backend directory to sys.path
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "../../backend")))

from app.services.audit_logic import (
    is_low_confidence,
    detect_renewal_alert,
    detect_liability_anomaly,
    compute_risk_score
)

class TestConfidenceEvaluation:
    @pytest.mark.parametrize("clause,expected", [
        ({"confidence_score": 0.50}, True),
        ({"confidence_score": 0.74}, True),
        ({"confidence_score": 0.75}, False),
        ({"confidence_score": 0.98}, False),
        ({}, False),  # default 1.0
        ({"confidence_score": 0.95, "requires_review": True}, True),
        ({"confidence_score": 0.95, "requires_review": False}, False),
    ])
    def test_is_low_confidence(self, clause, expected):
        assert is_low_confidence(clause) == expected


class TestRenewalDetection:
    def test_renewal_text_with_deadline(self):
        clause = {
            "heading": "Term and Renewal",
            "category": "term",
            "text": "This agreement shall automatically renew for two years unless cancelled.",
            "deadlines": ["30 days prior to expiration"]
        }
        alerts = detect_renewal_alert(clause)
        assert len(alerts) == 1
        assert alerts[0]["alert_type"] == "auto_renewal_lockin"
        assert alerts[0]["severity"] == "high"
        assert "30 days prior to expiration" in alerts[0]["message"]

    def test_termination_category_with_deadline(self):
        clause = {
            "heading": "Early Termination",
            "category": "termination",
            "text": "Notice must be given in writing.",
            "deadlines": ["60 days written notice"]
        }
        alerts = detect_renewal_alert(clause)
        assert len(alerts) == 1
        assert alerts[0]["alert_type"] == "auto_renewal_lockin"

    def test_non_renewal_clause(self):
        clause = {
            "heading": "Confidentiality",
            "category": "confidentiality",
            "text": "Recipient shall maintain secrecy of proprietary data.",
            "deadlines": []
        }
        alerts = detect_renewal_alert(clause)
        assert alerts == []


class TestLiabilityAnomalyDetection:
    def test_anomaly_against_portfolio_average(self):
        clause = {
            "heading": "Indemnification",
            "category": "indemnity",
            "financial_impact_usd": 200000.0
        }
        # 200k > 1.5 * 30k (45k) -> Anomaly detected
        alert = detect_liability_anomaly(clause, avg_liability=30000.0)
        assert alert is not None
        assert alert["alert_type"] == "liability_anomaly"
        assert alert["severity"] == "critical"
        assert "$200,000.00" in alert["message"]

    def test_within_normal_portfolio_range(self):
        clause = {
            "heading": "Limitation of Liability",
            "category": "liability",
            "financial_impact_usd": 40000.0
        }
        # 40k <= 1.5 * 30k (45k) -> Normal
        alert = detect_liability_anomaly(clause, avg_liability=30000.0)
        assert alert is None

    def test_empty_portfolio_fallback_threshold(self):
        # When avg_liability is 0.0, fallback threshold is $50k
        clause_high = {"heading": "Indemnity", "category": "indemnity", "financial_impact_usd": 65000.0}
        clause_low = {"heading": "Indemnity", "category": "indemnity", "financial_impact_usd": 35000.0}
        
        assert detect_liability_anomaly(clause_high, avg_liability=0.0) is not None
        assert detect_liability_anomaly(clause_low, avg_liability=0.0) is None

    def test_unrelated_category_ignored(self):
        clause = {
            "heading": "Warranty Scope",
            "category": "warranty",
            "financial_impact_usd": 500000.0
        }
        alert = detect_liability_anomaly(clause, avg_liability=30000.0)
        assert alert is None


class TestRiskScoreComputation:
    def test_zero_clauses(self):
        assert compute_risk_score([]) == 0

    def test_all_low_risk(self):
        clauses = [{"risk_level": "low"}, {"risk_level": "medium"}]
        assert compute_risk_score(clauses) == 0

    def test_mixed_severity_formula(self):
        # 1 critical (3 pts) + 2 high (4 pts) + 1 low confidence flag (1 pt) = 8
        clauses = [
            {"risk_level": "critical"},
            {"risk_level": "high"},
            {"risk_level": "high"},
            {"risk_level": "low"}
        ]
        assert compute_risk_score(clauses, low_confidence_count=1) == 8

    def test_capped_at_ten(self):
        # 4 critical (12 pts) -> capped at 10
        clauses = [{"risk_level": "critical"} for _ in range(4)]
        assert compute_risk_score(clauses) == 10

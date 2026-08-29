"""API contract tests using FastAPI TestClient (CI-safe, mocked backend)."""
import os
import sys
import uuid
import pytest
from unittest.mock import patch, MagicMock

# Add backend directory to sys.path
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "../../backend")))

# Set dummy env vars for CI environment
os.environ["APP_ENV"] = "test"
os.environ["GOOGLE_CLOUD_PROJECT"] = "test-project"
os.environ["CLICKHOUSE_HOST"] = ""
os.environ["CLICKHOUSE_PASSWORD"] = "dummy"

from app.main import app
from fastapi.testclient import TestClient

client = TestClient(app, raise_server_exceptions=False)

class TestContractCreationAPI:
    @patch("app.services.clickhouse_client.get_contract")
    @patch("app.services.clickhouse_client.insert_contract")
    def test_create_contract_valid_payload(self, mock_insert, mock_get):
        cid = uuid.uuid4()
        mock_insert.return_value = cid
        mock_get.return_value = {
            "id": str(cid),
            "name": "Global Enterprise MSA 2026",
            "document_title": "Master Cloud Services Agreement",
            "created_at": "2026-08-29T10:00:00",
            "total_clauses": 0,
            "risk_score": 0,
            "status": "queued",
            "needs_review_count": 0,
            "processing_error": None
        }
        payload = {
            "name": "Global Enterprise MSA 2026",
            "document_title": "Master Cloud Services Agreement"
        }
        res = client.post("/api/contracts", json=payload)
        assert res.status_code == 200
        data = res.json()
        assert data["name"] == payload["name"]
        assert data["document_title"] == payload["document_title"]
        assert data["status"] == "queued"
        assert "id" in data
        mock_insert.assert_called_once()

    def test_create_contract_missing_required_fields(self):
        # Missing 'document_title'
        res = client.post("/api/contracts", json={"name": "Incomplete Contract"})
        assert res.status_code == 422


class TestContractUploadAPI:
    def test_upload_non_pdf_rejected(self):
        cid = str(uuid.uuid4())
        files = {"file": ("test.txt", b"This is plain text not PDF", "text/plain")}
        res = client.post(f"/api/contracts/{cid}/upload", files=files)
        assert res.status_code == 400
        assert "Only PDF files supported" in res.json()["detail"]

    def test_upload_oversized_file_rejected(self):
        cid = str(uuid.uuid4())
        # Simulate oversized file (> 25MB)
        oversized_bytes = b"%PDF-1.4 " + (b"0" * (26 * 1024 * 1024))
        files = {"file": ("oversized.pdf", oversized_bytes, "application/pdf")}
        res = client.post(f"/api/contracts/{cid}/upload", files=files)
        assert res.status_code == 400
        assert "File too large (>25MB)" in res.json()["detail"]

    @patch("app.services.clickhouse_client.update_contract_status")
    @patch("app.services.autonomous_worker.run_autonomous_audit_pipeline")
    def test_upload_valid_pdf_dispatches_background_task(self, mock_pipeline, mock_status):
        cid = str(uuid.uuid4())
        valid_pdf = b"%PDF-1.4\n1 0 obj\n<< /Type /Catalog >>\nendobj\ntrailer\n<< /Root 1 0 R >>\n%%EOF"
        files = {"file": ("sample_agreement.pdf", valid_pdf, "application/pdf")}
        
        res = client.post(f"/api/contracts/{cid}/upload", files=files)
        assert res.status_code == 200
        data = res.json()
        assert data["status"] == "queued"
        assert data["async_action_triggered"] is True
        assert data["contract_id"] == cid
        mock_status.assert_called_once()


class TestContractRetrievalAPI:
    @patch("app.services.clickhouse_client.get_contract")
    def test_get_nonexistent_contract_returns_404(self, mock_get):
        mock_get.return_value = None
        cid = str(uuid.uuid4())
        res = client.get(f"/api/contracts/{cid}")
        assert res.status_code == 404
        assert "Not found" in res.json()["detail"]

    @patch("app.services.clickhouse_client.get_contract")
    def test_get_existing_contract_returns_200(self, mock_get):
        cid = str(uuid.uuid4())
        mock_get.return_value = {
            "id": cid,
            "name": "Acme SaaS Agreement",
            "document_title": "Master Services Agreement",
            "created_at": "2026-08-29T10:00:00",
            "total_clauses": 5,
            "risk_score": 3,
            "status": "completed",
            "needs_review_count": 0,
            "processing_error": None
        }
        res = client.get(f"/api/contracts/{cid}")
        assert res.status_code == 200
        assert res.json()["id"] == cid
        assert res.json()["name"] == "Acme SaaS Agreement"

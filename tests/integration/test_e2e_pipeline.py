"""Live End-to-End Pipeline Integration Test for LexiParse.
NOTE: This integration test requires live Vertex AI (GOOGLE_CLOUD_PROJECT) and ClickHouse Cloud credentials.
"""
import os
import sys
import time
import uuid

# Add backend directory to sys.path
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "../../backend")))

from dotenv import load_dotenv
load_dotenv(os.path.abspath(os.path.join(os.path.dirname(__file__), "../../backend/.env")))

from app.services import clickhouse_client, autonomous_worker, adk_agent
import pymupdf

def create_sample_contract_pdf() -> bytes:
    doc = pymupdf.open()
    page = doc.new_page()
    text = """
    ENTERPRISE MANAGED CLOUD SERVICES AGREEMENT 2026

    1. Scope of Services:
    Vendor shall deliver enterprise cloud monitoring, automated incident response, and telemetry ingestion.

    2. Term and Auto-Renewal Constraint:
    This Agreement shall commence on April 1, 2026 for an initial term of two (2) years and shall automatically renew
    for successive two-year terms unless Customer provides written notice of non-renewal at least twenty (20) days prior
    to the expiration of the then-current term.

    3. Indemnification and Liability Ceiling:
    Customer shall defend, indemnify, and hold harmless Vendor from any third-party claims.
    Vendor's total aggregate liability under this Agreement shall not exceed $200,000.

    4. Regulatory Compliance and Sovereignty:
    Customer is solely responsible for ensuring all data stored or processed complies with applicable local, state,
    and international data protection and cross-border transfer laws.
    """
    page.insert_text((50, 50), text, fontsize=11)
    pdf_bytes = doc.tobytes()
    doc.close()
    return pdf_bytes

def run_integration_test():
    print("=" * 60)
    print("RUNNING LIVE END-TO-END PIPELINE INTEGRATION TEST")
    print("=" * 60)
    
    cid = clickhouse_client.insert_contract(
        name="Apex Cloud Services MSA (Integration Test)",
        document_title="Enterprise Managed Cloud Services Agreement 2026"
    )
    print(f"1. Created Contract Record: {cid}")
    
    pdf_bytes = create_sample_contract_pdf()
    print(f"2. Generated Synthetic PDF: {len(pdf_bytes)} bytes")
    
    print("3. Executing Autonomous Background Audit Pipeline...")
    autonomous_worker.run_autonomous_audit_pipeline(cid, pdf_bytes)
    
    contract = clickhouse_client.get_contract(cid)
    clauses = clickhouse_client.get_clauses(cid)
    alerts = clickhouse_client.get_alerts(cid)
    
    print(f"4. Audit Status: {contract.get('status')}")
    print(f"5. Extracted Clauses: {len(clauses)}")
    print(f"6. Dispatched Proactive Alerts: {len(alerts)}")
    
    assert len(clauses) > 0, "No clauses extracted"
    assert len(alerts) > 0, "No alerts generated"
    
    print("7. Testing ADK Agent Query Tool Calling...")
    res = adk_agent.run_query("What is the auto-renewal deadline and liability comparison?", str(cid))
    print(f"8. ADK Agent Response:\n{res.get('answer')[:200]}...\n")
    print("[SUCCESS] Live E2E Pipeline Integration Test Passed!")

if __name__ == "__main__":
    run_integration_test()

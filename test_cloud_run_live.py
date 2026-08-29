"""Live Cloud Run End-to-End Test for LexiParse."""
import time
import requests
import fitz

CLOUD_RUN_URL = "https://lexiparse-api-526506102723.asia-southeast1.run.app"

def create_sample_contract_pdf() -> bytes:
    doc = fitz.open()
    page = doc.new_page()
    text = """
    ENTERPRISE CLOUD MASTER SERVICES AGREEMENT 2026
    
    1. Scope of Managed Services:
    Vendor shall provide Tier-1 enterprise cloud management, telemetry, and automated security orchestration.
    
    2. Term and Auto-Renewal Constraint:
    This Agreement takes effect on April 1, 2026 for a two-year initial term.
    This Agreement shall automatically renew for additional two-year periods unless Customer provides 
    written notice of non-renewal at least twenty (20) days prior to the expiration date.
    
    3. Indemnification & Liability Ceiling:
    Customer shall defend, indemnify, and hold harmless Vendor against any third-party claims.
    Vendor's total aggregate liability under this Agreement shall not exceed $200,000.
    
    4. Compliance and Sovereignty Obligations:
    Customer shall bear all sole operational and financial liability for any unspecified cross-border
    data sovereignty dictates or unannounced regional regulatory compliance statutes.
    """
    page.insert_text((50, 72), text, fontsize=11)
    pdf_bytes = doc.write()
    doc.close()
    return pdf_bytes

def test_live_cloud_run():
    print("==================================================")
    print(f"Targeting Live Cloud Run Service: {CLOUD_RUN_URL}")
    print("==================================================")
    
    # 1. Health check
    print("\n1. Testing Health Endpoint...")
    h_res = requests.get(f"{CLOUD_RUN_URL}/api/health", timeout=10)
    print(f"   Response [{h_res.status_code}]: {h_res.json()}")
    assert h_res.status_code == 200, "Health check failed"
    
    # 2. Ingest Contract
    print("\n2. Creating Contract Record on Cloud Run...")
    c_res = requests.post(
        f"{CLOUD_RUN_URL}/api/contracts",
        json={"name": "Live Cloud Run Enterprise Contract", "document_title": "Enterprise Cloud Master Services Agreement 2026"},
        timeout=10
    )
    print(f"   Response [{c_res.status_code}]: {c_res.json()}")
    contract_id = c_res.json()["id"]
    
    # 3. Upload Document
    print("\n3. Uploading Contract PDF (Dispatches Autonomous Background Worker)...")
    pdf_bytes = create_sample_contract_pdf()
    files = {"file": ("enterprise_contract.pdf", pdf_bytes, "application/pdf")}
    up_res = requests.post(f"{CLOUD_RUN_URL}/api/contracts/{contract_id}/upload", files=files, timeout=15)
    print(f"   Upload Response [{up_res.status_code}]: {up_res.json()}")
    assert up_res.json()["status"] == "queued", "Status should be queued"
    
    # 4. Poll Dashboard for autonomous completion
    print("\n4. Polling Live Dashboard for Autonomous Execution...")
    final_data = None
    for attempt in range(15):
        time.sleep(3)
        try:
            d_res = requests.get(f"{CLOUD_RUN_URL}/api/contracts/{contract_id}/dashboard", timeout=10)
            if d_res.status_code == 200:
                d_data = d_res.json()
                status = d_data["contract"]["status"]
                print(f"   [T+{attempt*3+3}s] Contract Status: {status} | Clauses: {len(d_data.get('clauses', []))} | Alerts: {len(d_data.get('alerts', []))}")
                if status in ["needs_review", "completed"]:
                    final_data = d_data
                    break
            else:
                print(f"   [T+{attempt*3+3}s] Status code {d_res.status_code}: {d_res.text[:100]}")
        except Exception as ex:
            print(f"   [T+{attempt*3+3}s] Poll note: {ex}")
            
    assert final_data is not None, "Autonomous worker did not complete within timeout"
    
    print(f"\n   [OK] Autonomous Evaluation Completed!")
    print(f"   - Final Status: {final_data['contract']['status']}")
    print(f"   - Needs Review Count: {final_data['contract']['needs_review_count']}")
    print(f"   - Risk Score: {final_data['contract']['risk_score']}/10")
    
    print(f"\n5. Proactive Alerts Dispatched ({len(final_data['alerts'])} alerts):")
    for a in final_data["alerts"]:
        print(f"   [ALERT] [{a.get('severity').upper()}] {a.get('title')}")
        print(f"      {a.get('message')}")
        print(f"      -> Action: {a.get('action_recommendation')}")
        
    # 6. Test ADK Agent Q&A
    print("\n6. Testing Google ADK Agent Live Tool Calling on Cloud Run...")
    q_res = requests.post(
        f"{CLOUD_RUN_URL}/api/query/{contract_id}",
        json={"question": "What is the auto-renewal deadline and how does our liability compare to other contracts?"},
        timeout=30
    )
    print(f"   Agent Response [{q_res.status_code}]:")
    print(q_res.json().get("answer"))
    
    print("\n==================================================")
    print("[SUCCESS] LIVE CLOUD RUN E2E VALIDATION 100% SUCCESSFUL!")

if __name__ == "__main__":
    test_live_cloud_run()

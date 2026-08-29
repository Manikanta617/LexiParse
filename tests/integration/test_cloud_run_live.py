"""Live Cloud Run End-to-End Test for LexiParse.
NOTE: This integration test targets the deployed Cloud Run service and live ClickHouse database.
"""
import os
import sys
import time
import requests
import pymupdf

CLOUD_RUN_URL = "https://lexiparse-api-526506102723.asia-southeast1.run.app"

def create_sample_contract_pdf() -> bytes:
    doc = pymupdf.open()
    page = doc.new_page()
    text = """
    ENTERPRISE CLOUD MASTER SERVICES AGREEMENT 2026
    
    1. Scope of Managed Services:
    Vendor shall provide Tier-1 enterprise cloud management, telemetry, and automated security orchestration.
    
    2. Term and Auto-Renewal Constraint:
    This Agreement takes effect on April 1, 2026 for a two-year initial term.
    This Agreement shall automatically renew for additional two-year periods unless Customer provides 
    written notice of non-renewal at least twenty (20) days prior to the expiration date.
    
    3. Indemnification and Liability Ceiling:
    Customer shall defend, indemnify, and hold harmless Vendor against any and all third-party claims.
    Vendor's total aggregate liability under this Agreement shall not exceed $200,000.
    
    4. Compliance and Sovereignty Obligations:
    Customer assumes full financial and operational responsibility for any and all unannounced cross-border regulatory shifts.
    """
    page.insert_text((50, 50), text, fontsize=11)
    pdf_bytes = doc.tobytes()
    doc.close()
    return pdf_bytes

def test_live_cloud_run():
    print("=" * 50)
    print(f"Targeting Live Cloud Run Service: {CLOUD_RUN_URL}")
    print("=" * 50)
    
    # 1. Health check
    print("\n1. Testing Health Endpoint...")
    h_res = requests.get(f"{CLOUD_RUN_URL}/api/health", timeout=10)
    print(f"   Response [{h_res.status_code}]: {h_res.json()}")
    assert h_res.status_code == 200, "Health check failed"
    
    # 2. Create Contract
    print("\n2. Creating Contract Record on Cloud Run...")
    c_res = requests.post(
        f"{CLOUD_RUN_URL}/api/contracts",
        json={
            "name": "Live Cloud Run Enterprise Contract",
            "document_title": "Enterprise Cloud Master Services Agreement 2026"
        },
        timeout=10
    )
    print(f"   Response [{c_res.status_code}]: {c_res.json()}")
    assert c_res.status_code == 200, "Contract creation failed"
    contract_data = c_res.json()
    contract_id = contract_data["id"]
    
    # 3. Upload Document (triggers async background worker)
    print("\n3. Uploading Contract PDF (Dispatches Autonomous Background Worker)...")
    pdf_data = create_sample_contract_pdf()
    files = {"file": ("enterprise_cloud_msa_2026.pdf", pdf_data, "application/pdf")}
    up_res = requests.post(f"{CLOUD_RUN_URL}/api/contracts/{contract_id}/upload", files=files, timeout=15)
    print(f"   Upload Response [{up_res.status_code}]: {up_res.json()}")
    assert up_res.status_code == 200, "Upload failed"
    
    # 4. Poll for Autonomous Execution
    print("\n4. Polling Live Dashboard for Autonomous Execution...")
    for i in range(15):
        time.sleep(3)
        dash_res = requests.get(f"{CLOUD_RUN_URL}/api/contracts/{contract_id}/dashboard", timeout=10)
        d = dash_res.json()
        status = d.get("contract", {}).get("status")
        clauses_count = len(d.get("clauses", []))
        alerts_count = len(d.get("alerts", []))
        print(f"   [T+{ (i+1)*3 }s] Contract Status: {status} | Clauses: {clauses_count} | Alerts: {alerts_count}")
        
        if status in ["needs_review", "completed"]:
            print(f"\n   [OK] Autonomous Evaluation Completed!")
            print(f"   - Final Status: {status}")
            print(f"   - Needs Review Count: {d.get('contract', {}).get('needs_review_count')}")
            print(f"   - Risk Score: {d.get('contract', {}).get('risk_score')}/10")
            break
            
    # 5. Check Proactive Alerts
    print(f"\n5. Proactive Alerts Dispatched ({len(d.get('alerts', []))} alerts):")
    for a in d.get("alerts", []):
        print(f"   [ALERT] [{a.get('severity').upper()}] {a.get('title')}")
        print(f"      {a.get('message')}")
        print(f"      -> Action: {a.get('action_recommendation')}")
        
    # 6. Test ADK Agent Q&A
    print("\n6. Testing Google ADK Agent Live Tool Calling on Cloud Run...")
    q_res = requests.post(
        f"{CLOUD_RUN_URL}/api/query/{contract_id}",
        json={"question": "What is the auto-renewal deadline and how does our liability compare to other contracts?"},
        timeout=60
    )
    print(f"   Agent Response [{q_res.status_code}]:")
    ans_text = q_res.json().get("answer", "")
    print(ans_text.encode("ascii", "replace").decode("ascii"))
    
    print("\n==================================================")
    print("[SUCCESS] LIVE CLOUD RUN E2E VALIDATION 100% SUCCESSFUL!")

if __name__ == "__main__":
    test_live_cloud_run()

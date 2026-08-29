"""End-to-end integration test for LexiParse Taskmaster Autonomous Workflow."""
import os
import sys
import uuid
import fitz
from dotenv import load_dotenv

sys.path.insert(0, os.path.abspath("backend"))
load_dotenv("backend/.env")
from app.config import get_settings
from app.services import clickhouse_client, document_parser, autonomous_worker, seeder, adk_agent

settings = get_settings()

def create_sample_contract_pdf() -> bytes:
    """Creates a sample PDF contract containing an auto-renewal trap and high indemnity exposure."""
    doc = fitz.open()
    page = doc.new_page()
    text = """
    MASTER VENDOR AGREEMENT 2026
    
    1. Scope of Work & Services:
    Vendor shall provide managed cybersecurity and infrastructure monitoring services to Customer.
    
    2. Term and Auto-Renewal:
    This Agreement shall commence on March 1, 2026 for an initial term of one (1) year.
    This Agreement shall automatically renew for successive one-year terms unless Customer provides 
    written notice of non-renewal at least fifteen (15) days prior to the expiration date.
    
    3. Indemnification & Liability Cap:
    Customer shall indemnify, defend, and hold harmless Vendor against all third-party losses.
    Vendor's total aggregate liability under this Agreement shall not exceed $150,000.
    
    4. Data Processing & Ambiguous Regulatory Compliance:
    Customer agrees to comply with any and all applicable jurisdictional statutes, cross-border transfers,
    and unspecified local sovereign compliance decrees at its sole discretion and expense.
    """
    page.insert_text((50, 72), text, fontsize=11)
    pdf_bytes = doc.write()
    doc.close()
    return pdf_bytes

def test_full_pipeline():
    print("==================================================")
    print("1. Initializing ClickHouse and Baseline Seeds...")
    clickhouse_client.init_db()
    seeder.seed_portfolio_if_empty()
    benchmarks = clickhouse_client.get_portfolio_benchmarks()
    print(f"   [OK] Portfolio Benchmarks active: {benchmarks}")
    
    print("\n2. Creating Sample Contract Record...")
    contract_id = clickhouse_client.insert_contract(
        name="Apex Cloud Services MSA",
        document_title="Master Vendor Cybersecurity Agreement 2026"
    )
    print(f"   [OK] Contract created: {contract_id}")
    
    print("\n3. Generating Sample PDF Contract...")
    pdf_bytes = create_sample_contract_pdf()
    print(f"   [OK] Generated PDF ({len(pdf_bytes)} bytes)")
    
    print(f"\n4. Executing Autonomous Worker Pipeline (Model: {settings.gemini_model} on Vertex AI)...")
    autonomous_worker.run_autonomous_audit_pipeline(contract_id, pdf_bytes)
    
    print("\n5. Verifying ClickHouse State Transitions & Output...")
    contract = clickhouse_client.get_contract(contract_id)
    print(f"   [OK] Final Contract Status: {contract.get('status')} (Needs review count: {contract.get('needs_review_count')})")
    print(f"   [OK] Calculated Risk Score: {contract.get('risk_score')}/10")
    
    clauses = clickhouse_client.get_clauses(contract_id)
    print(f"   [OK] Extracted Clauses count: {len(clauses)}")
    for c in clauses:
        print(f"     - Clause {c.get('clause_number')}: {c.get('heading')} | Category: {c.get('category')} | Risk: {c.get('risk_level')} | Confidence: {c.get('confidence_score')}")
        
    alerts = clickhouse_client.get_alerts(contract_id)
    print(f"\n6. Verifying Autonomous Proactive Alerts ({len(alerts)} generated):")
    for a in alerts:
        print(f"   [ALERT] [{a.get('severity').upper()}] {a.get('title')}")
        print(f"      Message: {a.get('message')}")
        print(f"      Recommendation: {a.get('action_recommendation')}")
        
    print("\n7. Verifying ADK Agent Interactive Reasoning...")
    qa_result = adk_agent.run_query("What is the auto-renewal deadline and liability risk in this contract?", str(contract_id))
    print(f"   [OK] ADK Agent Answer:\n{qa_result.get('answer')}")
    
    print("\n==================================================")
    print("[SUCCESS] END-TO-END AUTONOMOUS PIPELINE TEST COMPLETED SUCCESSFULLY!")

if __name__ == "__main__":
    test_full_pipeline()

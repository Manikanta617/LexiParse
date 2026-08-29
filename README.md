# LexiParse — Autonomous AI Contract Analyst & Workflow Auditor

**Core Technologies:** Gemini 3.5 Flash (Google Vertex AI) | Google Agent Development Kit (ADK) | ClickHouse Cloud | FastAPI | Next.js 14  
**Live Application:** [https://lexiparse-app.web.app](https://lexiparse-app.web.app)  
**API Backend:** [https://lexiparse-api-526506102723.asia-southeast1.run.app](https://lexiparse-api-526506102723.asia-southeast1.run.app)  

---

## 🎯 Executive Summary
Standard commercial AI tools are passive chatbots that sit waiting for user prompts. In legal and procurement workflows, this passivity causes critical deadlines and exposure risks to slip through unnoticed—such as buried 20-day auto-renewal traps, unilateral indemnity shifts, and aggressive liability caps.

**LexiParse** is an **autonomous contract workflow agent** that takes unattended action the moment an agreement is ingested:
- **Unattended Background Evaluation:** Dispatches asynchronous auditing pipelines via FastAPI background workers without blocking client requests.
- **Proactive Anomaly & Deadline Detection:** Cross-checks renewal notice dates against contract commencement schedules, benchmarks liabilities against portfolio historical medians in ClickHouse Cloud, and automatically dispatches structured alerts.
- **Graceful Failure & Confidence Routing:** When extraction confidence falls below 75% or ambiguous phrasing is detected, LexiParse routes the clause to a dedicated **Confidence Review Queue** rather than asserting uncertainty as fact.
- **SQL Transparency via ClickHouse & Google ADK:** Every risk index, financial exposure sum, and deadline metric is computed with verifiable ClickHouse SQL queries coordinated by Google ADK with read-only query guardrails.

---

## 🏗️ System Architecture

```text
  [ Client / Frontend ]
         │
         │  1. Ingest PDF Contract
         ▼
  ┌─────────────────────────────────────────────────────────────┐
  │ Google Cloud Run / FastAPI Backend API                     │
  │  - POST /api/contracts/{id}/upload                          │
  │     ├──► Immediate Response: 200 OK { status: "queued" }    │
  │     └──► Dispatches Background Async Worker                 │
  └──────────────────────────────┬──────────────────────────────┘
                                 │
                                 ▼
  ┌─────────────────────────────────────────────────────────────┐
  │ Autonomous Background Worker (Unattended Execution)         │
  │                                                             │
  │  1. Google Vertex AI (Gemini 3.5 Flash)                     │
  │     - Deep clause extraction & confidence scoring           │
  │     - Nuance & ambiguity detection                          │
  │                                                             │
  │  2. Portfolio Benchmarking & Risk Engine                    │
  │     - Auto-renewal & notice deadline identification         │
  │     - Liability cap anomaly vs portfolio baseline median    │
  │                                                             │
  │  3. Proactive Alert Dispatcher                              │
  │     - Generates structured alerts & strategic counsel       │
  │     - Emits optional webhooks to external channels          │
  └──────────────────────────────┬──────────────────────────────┘
                                 │
                                 ▼
  ┌─────────────────────────────────────────────────────────────┐
  │ ClickHouse Cloud (State & Analytics Engine)                │
  │  - contracts (state: queued -> processing -> needs_review/  │
  │               completed / failed)                           │
  │  - clauses (confidence_score, requires_review, deadlines)   │
  │  - proactive_alerts (autonomous notifications)              │
  │  - contract_summary (real-time SQL aggregation view)        │
  └──────────────────────────────┬──────────────────────────────┘
                                 │
                                 ▼
  ┌─────────────────────────────────────────────────────────────┐
  │ Google ADK Agent (Multi-Step Tool Calling & Interactive Q&A)│
  └──────────────────────────────┬──────────────────────────────┘
                                 │
                                 ▼
  ┌─────────────────────────────────────────────────────────────┐
  │ Next.js 14 Dashboard (Proactive Alerts Feed + Review Queue) │
  └─────────────────────────────────────────────────────────────┘
```

---

## 🚀 Quick Start (Local Setup)

### Prerequisites
- Python 3.10+
- Node.js 18+ & npm
- Google Cloud Project with Vertex AI enabled (`aiplatform.googleapis.com`)
- ClickHouse Cloud instance

### 1. Backend Setup
```bash
cd backend

# Create and activate virtual environment
python -m venv venv
# On Windows:
venv\Scripts\activate
# On Linux/macOS:
# source venv/bin/activate

# Install dependencies
pip install -r requirements.txt

# Configure Environment Variables
cp .env.example .env
```

Edit `backend/.env` with your project credentials:
```env
GOOGLE_CLOUD_PROJECT=your-gcp-project-id
GOOGLE_CLOUD_LOCATION=us-central1
GOOGLE_APPLICATION_CREDENTIALS=./service-account.json
GEMINI_MODEL=gemini-3.5-flash

CLICKHOUSE_HOST=your-instance.clickhouse.cloud
CLICKHOUSE_PORT=8443
CLICKHOUSE_USERNAME=default
CLICKHOUSE_PASSWORD=your-password
CLICKHOUSE_DATABASE=default

APP_ENV=development
CORS_ORIGINS=http://localhost:3000
```

Run the backend server:
```bash
uvicorn app.main:app --reload --port 8080
```
Verify health: `http://localhost:8080/api/health`

### 2. Frontend Setup
```bash
cd ../frontend

# Install dependencies
npm install

# Configure local API URL
echo "NEXT_PUBLIC_API_URL=http://localhost:8080" > .env.local

# Launch Next.js App
npm run dev
```
Open `http://localhost:3000` in your browser.

---

## ☁️ Production Cloud Deployment

### Backend Deployment (Google Cloud Run with IAM Authentication)
Deploy to Cloud Run attaching a service account with `roles/aiplatform.user` directly:

```bash
cd backend

gcloud run deploy lexiparse-api \
  --source . \
  --region=asia-southeast1 \
  --service-account=your-sa@your-project.iam.gserviceaccount.com \
  --allow-unauthenticated \
  --min-instances=1 \
  --timeout=600 \
  --set-env-vars GOOGLE_CLOUD_PROJECT=your-project-id,GOOGLE_CLOUD_LOCATION=asia-southeast1,GEMINI_MODEL=gemini-3.5-flash,CLICKHOUSE_HOST=your-ch-host,CLICKHOUSE_PORT=8443,CLICKHOUSE_USERNAME=default,CLICKHOUSE_PASSWORD=your-password,CLICKHOUSE_DATABASE=default,CORS_ORIGINS=*,APP_ENV=production
```

### Frontend Deployment (Firebase Hosting)
```bash
cd frontend
npm run build
firebase deploy --only hosting
```

---

## 🧪 Automated Testing & CI/CD

LexiParse features a multi-tiered testing strategy separating hermetic CI test suites from live cloud integration verification:

### 1. Automated CI Test Suite (Zero External Dependencies)
Runs in GitHub Actions on every push/PR without external credentials:
```bash
# Run all unit and API contract tests (25 tests, < 2s)
pytest tests/unit tests/api -v
```
- **`tests/unit/test_audit_logic.py`**: Pure logic validation for confidence evaluation, auto-renewal detection, portfolio liability anomaly thresholds, and weighted risk score calculations.
- **`tests/api/test_contracts_api.py`**: FastAPI contract validation, payload sizing, PDF MIME type enforcement, and background worker dispatch assertions.

### 2. Live Cloud Integration Tests (Requires Live GCP & ClickHouse Credentials)
Run manually to verify live Vertex AI extraction and deployed Cloud Run infrastructure:
```bash
# Test local end-to-end extraction and ADK agent pipeline against live APIs
python tests/integration/test_e2e_pipeline.py

# Test live deployed Cloud Run service and ClickHouse Cloud database
python tests/integration/test_cloud_run_live.py
```

---

## 📄 License
This project is licensed under the [MIT License](LICENSE).

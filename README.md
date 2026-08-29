# LexiParse — Autonomous AI Contract Workflow & Auditor
## All Things Agentic Hackathon Submission

**Track:** **Taskmaster** (Autonomous Agentic Workflows)  
**AI Model:** **Gemini 3.5 Flash** via Vertex AI & Google ADK  
**Database:** ClickHouse Cloud  
**Hosting:** Google Cloud Run (Backend) + Firebase Hosting (Frontend)  
**Submission Deadline:** August 31, 2026

---

## 🎯 Executive Summary & Value Proposition
Standard legal tools are passive chatbots waiting for questions. **LexiParse** is an **autonomous workflow agent** that takes unattended action the moment a legal contract is ingested:
- **Unattended Background Evaluation:** Dispatches asynchronous auditing jobs via FastAPI background tasks without blocking client responses.
- **Proactive Anomaly & Deadline Detection:** Cross-checks renewal notice dates (e.g. 15/30/60-day auto-renewal traps), benchmarks indemnities against portfolio liabilities in ClickHouse, and emits proactive alerts.
- **Graceful Failure & Confidence Routing:** Low-confidence interpretations (<75%) and ambiguous clauses are automatically routed to a dedicated **Review Queue** rather than asserted as fact.
- **SQL Transparency via ClickHouse & Google ADK:** Every risk index, financial exposure sum, and deadline metric is computed with verifiable ClickHouse SQL queries coordinated by Google ADK.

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

Edit `backend/.env`:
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
ALERT_WEBHOOK_URL=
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

## ☁️ Secure Cloud Deployment (Google Cloud Run)

### Backend Deployment (IAM Role-Based Authentication)
On Cloud Run, we attach a service account with `roles/aiplatform.user` directly rather than packaging credential keys inside the container image:

```bash
cd backend

gcloud run deploy lexiparse-api \
  --source . \
  --region=us-central1 \
  --allow-unauthenticated \
  --min-instances=1 \
  --timeout=600 \
  --set-env-vars GOOGLE_CLOUD_PROJECT=your-project-id,GOOGLE_CLOUD_LOCATION=us-central1,GEMINI_MODEL=gemini-3.5-flash,CLICKHOUSE_HOST=your-ch-host,CLICKHOUSE_PORT=8443,CLICKHOUSE_USERNAME=default,CLICKHOUSE_PASSWORD=your-password,CLICKHOUSE_DATABASE=default
```

### Frontend Deployment
```bash
cd frontend
npm run build
firebase deploy --only hosting
```
Live Frontend URL: `https://lexiparse-app.web.app`

---

## 📋 Submission Checklist
- [x] **Track:** Taskmaster (Autonomous Action Workflows)
- [x] **Model:** Gemini 3.5 Flash (Vertex AI & ADK)
- [x] **Autonomous Action:** Unattended async background audit & proactive alert dispatch
- [x] **State Management:** ClickHouse persisted status lifecycle (`queued` → `processing` → `needs_review` / `completed`)
- [x] **Error & Confidence Handling:** Low-confidence extraction (<75%) routing to human review
- [x] **Live Frontend:** https://lexiparse-app.web.app
- [x] **Live Backend:** https://lexiparse-api-526506102723.asia-southeast1.run.app
- [x] **Video:** ~4 minutes, public link, demonstrates live unattended background execution and Google Cloud Run / Vertex AI proof
- [x] **Repo:** Public with MIT license



# LexiParse: Hackathon Submission Details & Demo Script

**Track Selected:** **Taskmaster** (Autonomous Agentic Workflows)  
**Project Name:** LexiParse — Autonomous AI Contract Analyst & Workflow Auditor  
**AI Model Used:** **Gemini 3.5 Flash** (via Vertex AI & Google Agent Development Kit)  
**Database:** ClickHouse Cloud  

---

## 1. Official Submission Text

### Features & Functionality
- **Autonomous Asynchronous Action Engine:** Ingests complex legal contracts (PDF) and immediately dispatches execution to an unattended background pipeline (FastAPI asynchronous background worker on Cloud Run configured with `--min-instances=1` and `--timeout=600`), executing end-to-end audits without blocking the client request or requiring subsequent user prompts.
- **Proactive Anomaly & Deadline Detection:** Cross-references renewal notice windows (e.g. 15/30/60/90-day auto-renewal locks), benchmarks liability caps against portfolio historical medians in ClickHouse, and automatically dispatches proactive alerts and webhooks for high-exposure terms.
- **State Persistence & Architectural Discipline:** Persists job execution states (`queued` → `processing` → `needs_review` / `completed` / `failed`) synchronously in ClickHouse Cloud, ensuring resilient recovery and real-time lifecycle visibility.
- **Graceful Failure & Confidence Routing:** When Gemini 3.5 Flash detects low extraction confidence (<75%) or legally ambiguous phrasing (e.g. unilateral indemnities or vague compliance shifts), it routes the item to a dedicated Human-in-the-Loop Review Queue with transparent reasoning rather than asserting uncertainty as fact.
- **Real-Time ClickHouse Analytics & SQL Transparency:** Clause-level risk indexes, category breakdowns, and financial exposure totals are calculated using fast, verifiable ClickHouse analytical queries.
- **Genuine Google ADK Orchestration:** An integrated Google Agent Development Kit (ADK) agent coordinates multi-step tool calls across ClickHouse SQL queries, contract context retrieval, and portfolio benchmarking to provide empirical legal analysis with complete query visibility.

### Technologies Used
- **Google Vertex AI & Gemini 3.5 Flash:** High-precision legal reasoning, structural clause extraction, confidence scoring, and risk categorization.
- **Google Agent Development Kit (ADK):** Multi-step agent workflow orchestration and tool calling.
- **ClickHouse Cloud:** Ultra-fast analytical database for multi-contract liability aggregation, state tracking, and vector/relational querying.
- **FastAPI (Python 3.11):** High-performance asynchronous REST backend with background task worker pipeline.
- **Next.js 14 (React & TypeScript) & Tailwind CSS:** Responsive interface featuring a live Proactive Alert stream, Confidence Review queue, and visual risk analytics.
- **Google Cloud Run:** Serverless containerized backend hosting configured for sustained execution (`--min-instances=1`, `--timeout=600`).
- **PyMuPDF:** Document stream processing and text chunking.

### Other Data Sources Used
- **Synthesized Commercial Legal Portfolio:** Pre-seeded baseline enterprise agreements (Acme SaaS Master Agreement, Global Tech Bilateral NDA, Cloud Infrastructure Hosting SLA) stored in ClickHouse Cloud. This establishes empirical portfolio benchmarks (median liability caps, standard renewal notice windows) against which newly ingested contracts are automatically cross-checked.

### Findings & Learnings
- **Moving from Chatbots to Autonomous Workflows:** Replacing synchronous chat with asynchronous event-driven auditing elevated the tool from an informational helper to a real operational asset that works while the legal team is offline.
- **The Power of Visible Graceful Degradation:** Legal contracts are fraught with edge-case ambiguities. Routing low-confidence interpretations to an explicit review queue builds user trust far better than attempting to force a binary answer.
- **ClickHouse + Gemini 3.5 Flash Synergy:** Pairing Gemini 3.5 Flash’s high extraction throughput with ClickHouse’s lightning-fast analytical aggregations allows instant portfolio-level benchmarking (e.g., detecting that a $150,000 indemnity cap is in the 95th percentile of vendor risk) in single-digit milliseconds.

---

## 2. 4-Minute Demo Video Script (Structured Step-by-Step)

| Timestamp | Section | Script / Action | Visual on Screen |
|---|---|---|---|
| **0:00 - 0:40** | **Specific Friction / Problem** | *"Legal and procurement teams lose millions annually not because they didn't read contracts, but because crucial deadlines slip through the cracks—hidden 15-day auto-renewal traps, uncapped indemnities, and liability shifts buried across dozens of pages. Today's AI tools are just passive search boxes that wait for you to ask the right question."* | Highlighting complex contract PDF with buried auto-renewal clause and unilateral indemnity section. |
| **0:40 - 1:00** | **One-Sentence Value Prop** | *"LexiParse is an autonomous contract workflow agent that ingests agreements, audits renewal traps and liability anomalies in the background, and proactively alerts your team before costly deadlines expire."* | LexiParse Taskmaster Dashboard showing active portfolio and live alert feed. |
| **1:00 - 2:30** | **LIVE Unedited Run (Async Autonomous Action)** | 1. Upload a vendor contract PDF with an aggressive 15-day auto-renewal notice and high liability cap.<br>2. Show immediate `200 OK` return with status `queued`.<br>3. Show backend background worker executing unattended.<br>4. Show live status updating to `needs_review` with 2 flagged nuance items.<br>5. Display Proactive Alert feed with auto-generated alerts (Renewal Lock-In & Liability Anomaly) and the Confidence Review Queue with flagged ambiguous clauses. | Live unedited screen recording of the browser upload flow and instant alert generation without typing any prompt. |
| **2:30 - 3:15** | **Google Cloud & Vertex AI Proof** | *"All reasoning runs on Google Cloud. Here is our live Google Cloud Run service, Vertex AI Gemini 3.5 Flash inference metrics, and ClickHouse Cloud database instance running analytical queries in real-time."* | Show Google Cloud Run console with active `lexiparse-api` service, Vertex AI request logs, and ClickHouse query console. |
| **3:15 - 4:00** | **ADK Architecture Walkthrough & Conclusion** | Walk through the architecture diagram: Cloud Run -> Async Background Worker -> Vertex AI (Gemini 3.5 Flash) -> ClickHouse Cloud -> Google ADK multi-tool agent -> Next.js frontend. Conclude with how LexiParse fulfills the Taskmaster track. | Architecture diagram with clean labeled boxes and final wrap-up. |

---

## 3. Submission Form Quick-Reference

- **Track:** Taskmaster (Autonomous Workflows)
- **Live Frontend:** https://lexiparse-app.web.app
- **Live API Backend:** https://lexiparse-api-526506102723.asia-southeast1.run.app
- **Public Repo:** https://github.com/Manikanta617/LexiParse.git
- **License:** MIT License
- **Video Duration:** ~4:00 (Public YouTube / Vimeo link)

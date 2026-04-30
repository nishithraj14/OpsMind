# 🚨 AI-Powered Incident Response Pipeline

> An autonomous, self-improving incident management system that ingests operational alerts, performs AI-assisted diagnosis, delivers actionable Slack notifications, and continuously learns from human feedback.

---

## 📌 Table of Contents

- [Overview](#overview)
- [Architecture](#architecture)
- [Folder Structure](#folder-structure)
- [Core Components](#core-components)
- [How It Works](#how-it-works)
- [Agentic AI Pipeline](#agentic-ai-pipeline)
- [Feedback & Learning Loop](#feedback--learning-loop)
- [Tech Stack](#tech-stack)
- [Getting Started](#getting-started)
- [Environment Variables](#environment-variables)
- [Running the System](#running-the-system)
- [API Reference](#api-reference)
- [Dashboard](#dashboard)

---
<img width="1902" height="974" alt="Recording2026-05-01004058-ezgif com-optimize" src="https://github.com/user-attachments/assets/2a5a8a77-1a84-4319-91a1-da2a6151f865" />

<img width="1914" height="836" alt="Screenshot 2026-05-01 005054" src="https://github.com/user-attachments/assets/d7948172-22ad-46a8-ae94-dce3d9ce8505" />

<img width="1915" height="898" alt="Screenshot 2026-05-01 005228" src="https://github.com/user-attachments/assets/8b2437dc-2e37-4701-833e-8f2371b2acb0" />




## Overview

This system solves a critical operational problem: **alert fatigue and slow incident diagnosis**.

Instead of engineers manually triaging every alert, this pipeline:

1. Ingests alerts from any monitoring tool via webhook
2. Runs multi-agent AI diagnosis to identify root cause and recommend remediation
3. Sends rich, actionable Slack notifications with one-click feedback buttons
4. Learns from human feedback to improve confidence over time
5. Visualizes AI quality and incident trends on a live dashboard

The result is a **closed-loop, self-improving incident response system** that gets smarter with every resolved incident.

---

## Architecture

```
┌─────────────────────────────────────────────────────────────────────┐
│                        END-TO-END FLOW                              │
│                                                                     │
│  Alert Source                                                       │
│      │                                                              │
│      ▼                                                              │
│  POST /webhook  ──►  Redis Queue  ──►  Worker                       │
│  (FastAPI)           (alerts_queue)    │                            │
│                                        ▼                           │
│                               Multi-Agent Pipeline                  │
│                         ┌──────────────────────────┐               │
│                         │  Supervisor               │               │
│                         │  ├── Log Agent (LLM)      │               │
│                         │  ├── Runbook Agent        │               │
│                         │  └── History Agent        │               │
│                         │         │                 │               │
│                         │  Synthesizer (LLM)        │               │
│                         │  Validator   (LLM)        │               │
│                         │  Feedback Agent           │               │
│                         └──────────────────────────┘               │
│                                        │                            │
│                                        ▼                            │
│                              Slack Notification                      │
│                         [✅ Resolved] [🔁 Escalate]                  │
│                                        │                            │
│                              Human Feedback                          │
│                                        │                            │
│                          ┌─────────────────────────┐               │
│                          │  PostgreSQL (feedback)   │               │
│                          │  Confidence Recalibration│               │
│                          │  Streamlit Dashboard     │               │
│                          └─────────────────────────┘               │
└─────────────────────────────────────────────────────────────────────┘
```

**Architecture style:** Event-driven microservice pipeline with async worker processing, LangGraph multi-agent orchestration, and a DB-backed learning feedback loop.

---

## Folder Structure

```
.
├── services/
│   ├── ingestion_api/          # FastAPI alert & Slack callback endpoints
│   │   ├── main.py             # App entry point: /webhook, /slack/actions
│   │   ├── routes.py           # Router-based webhook variant
│   │   ├── slack_actions.py    # Slack button callback handler
│   │   ├── feedback.py         # /feedback direct endpoint
│   │   ├── queue.py            # Shared Redis push helper
│   │   ├── service.py          # Dedup logic (SHA256 + Redis TTL)
│   │   └── schema.py           # AlertEvent Pydantic schema
│   │
│   ├── agent_engine/           # Worker runtime + LangGraph pipeline
│   │   ├── worker.py           # Continuous Redis consumer loop
│   │   ├── learning_engine.py  # Confidence recalibration from feedback DB
│   │   ├── main.py             # LangGraph graph runner (standalone)
│   │   └── graph/
│   │       ├── graph.py        # Graph definition & node wiring
│   │       └── nodes/
│   │           ├── log_agent.py       # LLM root issue extraction
│   │           ├── runbook_agent.py   # Rule-based runbook lookup
│   │           ├── history_agent.py   # Reward/penalty scoring from DB
│   │           ├── synthesis.py       # LLM signal merger → decision JSON
│   │           ├── validator.py       # LLM consistency checker
│   │           ├── feedback_agent.py  # Auto-derives success, stores feedback
│   │           └── supervisor.py      # Pass-through coordinator node
│   │
│   └── notification/
│       └── slack_notifier.py   # Slack rich message builder + Web API sender
│
├── core/
│   └── utils/
│       ├── db.py               # PostgreSQL connection helper
│       ├── feedback.py         # Inserts (alert, decision, success) → DB
│       ├── llm.py              # OpenAI chat-completion wrapper
│       └── vector_search.py    # Fetches recent feedback rows for context
│
├── scripts/
│   ├── send_alerts.py          # Test alert sender (targets local webhook)
│   └── dashboard.py            # Streamlit operational control-center
│
└── data/
    └── raw/                    # Static JSON datasets
        ├── alerts.json
        ├── incidents.json
        ├── runbooks.json
        ├── logs.json
        ├── services.json
        ├── topology.json
        ├── tools.json
        ├── feedback.json
        └── evaluation.json
```

---

## Core Components

### 1. Ingestion API (`services/ingestion_api/`)

The FastAPI entry point for the entire pipeline.

| Endpoint | Method | Purpose |
|---|---|---|
| `/webhook` | POST | Receive raw alerts from monitoring tools |
| `/slack/actions` | POST | Handle Slack button feedback callbacks |
| `/feedback` | POST | Accept direct structured feedback |

**Key behaviors:**
- Normalizes incoming alert JSON and enriches it with IDs and timestamps
- Deduplicates alerts using SHA256 hash + Redis TTL to prevent duplicate processing
- Pushes normalized alerts to the `alerts_queue` Redis list via `lpush`
- Routes Slack button callbacks to either re-trigger unresolved incidents or persist structured feedback

---

### 2. Agent Engine / Worker (`services/agent_engine/`)

The brain of the system. The worker continuously polls Redis and processes each alert.

**`worker.py` — Main processing loop:**
- Runs `rpop` against `alerts_queue` in a continuous loop
- For each alert: builds a decision, calls `learning_engine.adjust_confidence()`, then triggers Slack notification
- Handles failures gracefully without crashing the loop

**`learning_engine.py` — Confidence recalibration:**
- Queries the PostgreSQL feedback table for success/failure counts grouped by `root_cause`
- Applies the formula:

```
adjusted_confidence = base_confidence × (0.8 + 0.4 × success_rate)
                      capped at 1.0, rounded to 2 decimal places
```

- A root cause with 100% historical success rate pushes confidence toward `base × 1.2`
- A root cause with 0% success rate pulls confidence down to `base × 0.8`

---

### 3. Multi-Agent LangGraph Pipeline (`services/agent_engine/graph/`)

A LangGraph-based agentic pipeline that runs parallel specialist agents and synthesizes their findings.

```
supervisor
    ├── log_agent       →  LLM extracts root issue from alert text
    ├── runbook_agent   →  Rule-based lookup from runbook map
    └── history_agent   →  Scores candidates using reward/penalty from recent feedback
         │
    synthesis           →  LLM merges all signals → structured decision JSON
         │
    validator           →  LLM checks decision consistency, may lower confidence
         │
    feedback_agent      →  Auto-derives success flag, writes outcome to DB
```

Each node is independently testable and loosely coupled through the shared graph state.

---

### 4. Slack Notifier (`services/notification/`)

Sends rich Slack messages with full incident context and interactive action buttons.

Each Slack notification includes:
- Alert summary, severity, and affected service
- AI-generated root cause diagnosis
- Confidence score for the diagnosis
- Recommended remediation steps
- Two interactive buttons: **✅ Resolved** and **🔁 Escalate**

Button clicks POST back to `/slack/actions`, closing the feedback loop.

---

### 5. Dashboard (`scripts/dashboard.py`)

A Streamlit operational dashboard for monitoring AI quality in real time.

**Displays:**
- Total incident count over time
- AI diagnosis accuracy (% confirmed by human feedback)
- Top root causes by frequency
- Confidence score trends over time
- Per-incident feedback table with alert, decision, and outcome

---

## How It Works

### Step-by-Step Data Flow

```
1.  Alert arrives      →  POST /webhook
2.  Dedup check        →  SHA256 hash checked against Redis TTL
3.  Normalize + enrich →  Add alert_id, received_at timestamp
4.  Enqueue            →  lpush alerts_queue (Redis)
5.  Worker picks up    →  rpop from alerts_queue
6.  AI diagnosis       →  LangGraph pipeline OR base decision path
7.  Confidence adjust  →  learning_engine reads feedback DB stats
8.  Slack send         →  Rich notification with action buttons
9.  Human clicks       →  POST /slack/actions
10. Feedback stored    →  alert + decision + success → PostgreSQL
11. Learning update    →  Next alert with same root_cause uses updated stats
12. Dashboard          →  Reads feedback table → renders accuracy/confidence
```

---

## Agentic AI Pipeline

What makes this system "agentic":

**Parallel specialist agents** run simultaneously and independently:
- `log_agent` uses an LLM to extract root issues from raw alert text
- `runbook_agent` performs deterministic rule-based runbook lookup
- `history_agent` scores candidates using reward/penalty signals from historical feedback

**Autonomous synthesis:** The `synthesis` node uses an LLM to merge all three signals into a structured JSON decision — no human in the loop.

**Self-critique:** The `validator` node independently reviews the synthesized decision for consistency and can lower the confidence score if it detects contradictions.

**Continuous autonomous operation:** The worker loop processes alerts 24/7 without human intervention, making decisions and sending notifications automatically.

---

## Feedback & Learning Loop

The system learns from every human interaction:

```
Human clicks "Resolved" or "Escalate"
          │
          ▼
/slack/actions stores:
  - alert (JSON)
  - decision (JSON)
  - success (boolean)
          │
          ▼
PostgreSQL feedback table updated
          │
          ▼
Next alert with same root_cause →
  learning_engine reads success_count / total_count
          │
          ▼
Confidence score adjusted up or down
          │
          ▼
Higher-confidence diagnoses delivered to on-call team
```

Over time, frequently-confirmed root causes receive higher confidence scores, and frequently-rejected ones are flagged with lower confidence — giving on-call engineers calibrated signal, not just raw AI output.

---

## Tech Stack

| Layer | Technology |
|---|---|
| API Framework | FastAPI |
| Queue Transport | Redis (`lpush` / `rpop`) |
| Deduplication | Redis TTL + SHA256 |
| AI Orchestration | LangGraph + LangChain |
| LLM | OpenAI (GPT-4 class) |
| Database | PostgreSQL |
| ORM / DB Access | SQLAlchemy + psycopg2 |
| Notifications | Slack Web API (Block Kit) |
| Dashboard | Streamlit |
| Schema Validation | Pydantic |

---

## Getting Started

### Prerequisites

- Python 3.10+
- Redis (running locally or remote)
- PostgreSQL database
- Slack workspace with a Bot token and channel configured
- OpenAI API key

### Installation

```bash
# Clone the repo
git clone https://github.com/your-org/ai-incident-pipeline.git
cd ai-incident-pipeline

# Create virtual environment
python -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt
```

---

## Environment Variables

Create a `.env` file in the project root:

```env
# Redis
REDIS_URL=redis://localhost:6379

# PostgreSQL
DATABASE_URL=postgresql://user:password@localhost:5432/incidents
# OR individual vars:
POSTGRES_HOST=localhost
POSTGRES_PORT=5432
POSTGRES_DB=incidents
POSTGRES_USER=your_user
POSTGRES_PASSWORD=your_password

# OpenAI
OPENAI_API_KEY=sk-...
OPENAI_MODEL=gpt-4o

# Slack
SLACK_BOT_TOKEN=xoxb-...
SLACK_CHANNEL=#incidents
SLACK_SIGNING_SECRET=your_signing_secret
```

---

## Running the System

### 1. Start the Ingestion API

```bash
uvicorn services.ingestion_api.main:app --host 0.0.0.0 --port 8000 --reload
```

The API will be available at `http://localhost:8000`.

### 2. Start the Worker

```bash
python services/agent_engine/worker.py
```

The worker will begin consuming alerts from Redis immediately.

### 3. Send Test Alerts

```bash
python scripts/send_alerts.py
```

This sends sample alert payloads to `http://localhost:8000/webhook` to verify the full pipeline end-to-end.

### 4. Start the Dashboard

```bash
streamlit run scripts/dashboard.py
```

The dashboard opens at `http://localhost:8501`.

### 5. (Optional) Run the LangGraph Pipeline Standalone

```bash
python services/agent_engine/main.py
```

Runs the full multi-agent graph with a sample input for development/testing.

---

## API Reference

### `POST /webhook`

Accepts an alert payload and queues it for processing.

**Request body:**
```json
{
  "service": "payments-api",
  "severity": "critical",
  "message": "DB connection pool exhausted. Latency spike detected.",
  "timestamp": "2025-05-01T12:00:00Z",
  "metadata": {
    "region": "us-east-1",
    "host": "prod-db-03"
  }
}
```

**Response:**
```json
{
  "status": "queued",
  "alert_id": "a1b2c3d4"
}
```

---

### `POST /slack/actions`

Receives Slack interactive component payloads (button clicks). Called automatically by Slack.

---

### `POST /feedback`

Submit structured feedback directly (for programmatic integrations).

**Request body:**
```json
{
  "alert": { ... },
  "decision": { ... },
  "success": true
}
```

---

## Dashboard

The Streamlit dashboard (`scripts/dashboard.py`) provides a real-time view of:

| Metric | Description |
|---|---|
| Total Incidents | Count of all processed alerts |
| AI Accuracy | % of diagnoses confirmed as correct by humans |
| Top Root Causes | Most frequent root causes across all incidents |
| Confidence Trend | How AI confidence evolves over time per root cause |
| Feedback Table | Full audit log: alert → decision → human outcome |

Access it at `http://localhost:8501` after running `streamlit run scripts/dashboard.py`.

---

## Data Flow Diagram

```
┌──────────┐    POST     ┌──────────────┐   lpush   ┌───────┐
│ Monitor  │ ──────────► │ Ingestion API │ ────────► │ Redis │
│  Tool    │  /webhook   │  (FastAPI)   │           │ Queue │
└──────────┘             └──────────────┘           └───────┘
                                                         │
                                                       rpop
                                                         │
                                                         ▼
                                                  ┌────────────┐
                                                  │   Worker   │
                                                  │  (Python)  │
                                                  └─────┬──────┘
                                                        │
                                              ┌─────────┴──────────┐
                                              │  LangGraph Agents  │
                                              │  + LLM Synthesis   │
                                              │  + Confidence Adj  │
                                              └─────────┬──────────┘
                                                        │
                                                        ▼
                                              ┌─────────────────────┐
                                              │   Slack Notifier    │
                                              │  [✅ OK] [🔁 Escalate]│
                                              └─────────┬───────────┘
                                                        │ Button click
                                                        ▼
                                              ┌─────────────────────┐
                                              │  /slack/actions      │
                                              │  → PostgreSQL        │
                                              │  → Confidence update │
                                              └─────────┬───────────┘
                                                        │
                                                        ▼
                                              ┌─────────────────────┐
                                              │ Streamlit Dashboard  │
                                              │  Accuracy / Trends  │
                                              └─────────────────────┘
```

---

## Contributing

1. Fork the repo and create a feature branch
2. Run existing tests before making changes
3. Add tests for new logic, especially in `agent_engine/graph/nodes/`
4. Submit a PR with a clear description of the change and its impact on the feedback loop

---

## License

MIT License. See `LICENSE` for details.

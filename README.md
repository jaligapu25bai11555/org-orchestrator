<![CDATA[# 🏛️ Org-Orchestrator

**AI-Powered Compliance Management Orchestration Platform**

> Enterprise-grade module for converting compliance action items into executable organizational workflows. Part of the autonomous compliance management platform for banks and regulated enterprises.

---

## 📐 Architecture Overview

```
┌──────────────────┐     ┌───────────────────────────┐     ┌──────────────────┐
│                  │     │     ORG-ORCHESTRATOR       │     │                  │
│   NLP-Jurist     │────▶│                           │────▶│   Auto-Auditor   │
│   Agent          │     │  ┌─────────────────────┐  │     │   Agent          │
│                  │     │  │  MAP Ingestion API   │  │     │                  │
│  Creates MAPs    │     │  └────────┬────────────┘  │     │  Validates       │
│  from regulatory │     │           │               │     │  execution       │
│  documents       │     │  ┌────────▼────────────┐  │     │                  │
└──────────────────┘     │  │  Routing Engine      │  │     └────────┬─────────┘
                         │  │  (Rule-based / ML)   │  │              │
                         │  └────────┬────────────┘  │              │
                         │           │               │     ┌────────▼─────────┐
                         │  ┌────────▼────────────┐  │     │ POST /tasks/{id} │
                         │  │  Task Lifecycle      │  │◀────│ /validation-     │
                         │  │  Manager             │  │     │  result          │
                         │  └────────┬────────────┘  │     └──────────────────┘
                         │           │               │
                         │  ┌────────▼────────────┐  │
                         │  │  Escalation Engine   │  │
                         │  └────────┬────────────┘  │
                         │           │               │
                         │  ┌────────▼────────────┐  │
                         │  │  Audit Trail System  │  │
                         │  └─────────────────────┘  │
                         │                           │
                         │  ┌─────────────────────┐  │
                         │  │  Background Workers  │  │
                         │  │  (Deadline Watcher)  │  │
                         │  └─────────────────────┘  │
                         └───────────────────────────┘
```

### Component Breakdown

| Component | Purpose | Location |
|-----------|---------|----------|
| **MAP Ingestion** | Receives compliance action points | `app/routers/maps.py` |
| **Routing Engine** | Classifies & routes tasks to departments | `app/services/router_service.py` |
| **Task Lifecycle** | Manages status transitions | `app/services/task_service.py` |
| **Escalation Engine** | Auto-escalates overdue/failed tasks | `app/escalation/escalation_service.py` |
| **Audit Trail** | Immutable compliance-grade logging | `app/audit/audit_service.py` |
| **Orchestrator** | High-level façade coordinating all services | `app/orchestration/orchestrator.py` |
| **Deadline Watcher** | Background worker for overdue detection | `app/orchestration/deadline_watcher.py` |
| **Notification System** | Simulated email/SMS notifications | `app/services/notification_service.py` |
| **Webhook Service** | Outbound event hooks (placeholder) | `app/services/webhook_service.py` |

---

## 🛠️ Tech Stack

| Layer | Technology |
|-------|------------|
| Framework | FastAPI (async) |
| ORM | SQLAlchemy 2.0 (async) |
| Database | SQLite (via aiosqlite) — swap to PostgreSQL for production |
| Validation | Pydantic v2 |
| Config | pydantic-settings + `.env` |
| Migrations | Alembic-ready structure |
| Containerization | Docker (multi-stage) |

---

## 🚀 Quick Start

### Prerequisites

- Python 3.11+
- pip or uv

### 1. Clone & Install

```bash
cd org_orchestrator
pip install -r requirements.txt
```

### 2. Configure Environment

```bash
cp .env.example .env
# Edit .env if needed (defaults work out of the box)
```

### 3. Run the Server

```bash
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

### 4. Open API Docs

- **Swagger UI**: [http://localhost:8000/docs](http://localhost:8000/docs)
- **ReDoc**: [http://localhost:8000/redoc](http://localhost:8000/redoc)

---

## 🐳 Docker

```bash
docker build -t org-orchestrator .
docker run -p 8000:8000 org-orchestrator
```

---

## 📡 API Reference & Sample Requests

### Health Check

```bash
curl http://localhost:8000/health
```

### 1. Ingest a MAP (Measurable Action Point)

```bash
curl -X POST http://localhost:8000/maps/ingest \
  -H "Content-Type: application/json" \
  -d '{
    "title": "Enable MFA for all employees",
    "category": "cybersecurity",
    "priority": "high",
    "deadline_days": 30,
    "source": "RBI Circular",
    "description": "All employees must use multi-factor authentication for all internal systems"
  }'
```

**Response** (201 Created):
```json
{
  "id": "a1b2c3d4-...",
  "title": "Enable MFA for all employees",
  "category": "cybersecurity",
  "priority": "high",
  "severity": 7,
  "status": "assigned",
  "department": "IT Security",
  "assigned_manager": "Arjun Mehta",
  "manager_email": "arjun.mehta@bank.ai",
  "division": "Technology",
  "deadline_days": 30,
  "deadline_at": "2026-06-19T18:05:00Z",
  "audit_history": [
    {"action": "task_created", "actor": "nlp_jurist_agent", ...},
    {"action": "task_assigned", "actor": "routing_engine", ...}
  ]
}
```

### 2. List Tasks (with filters)

```bash
# All tasks
curl http://localhost:8000/tasks

# Filter by status
curl "http://localhost:8000/tasks?status=assigned&priority=high&page=1&page_size=10"

# Filter by department
curl "http://localhost:8000/tasks?department=IT%20Security"
```

### 3. Get Task Details

```bash
curl http://localhost:8000/tasks/{task_id}
```

### 4. Start a Task

```bash
curl -X POST http://localhost:8000/tasks/{task_id}/start
```

### 5. Complete a Task

```bash
curl -X POST http://localhost:8000/tasks/{task_id}/complete
```

### 6. Submit Validation Result (Auto-Auditor)

```bash
# Passing validation
curl -X POST http://localhost:8000/tasks/{task_id}/validation-result \
  -H "Content-Type: application/json" \
  -d '{
    "result": "passed",
    "details": "100% of employees have MFA enabled"
  }'

# Failing validation (triggers auto-escalation)
curl -X POST http://localhost:8000/tasks/{task_id}/validation-result \
  -H "Content-Type: application/json" \
  -d '{
    "result": "failed",
    "details": "MFA only enabled for 62% of users, threshold is 100%"
  }'
```

### 7. Escalate a Task

```bash
curl -X POST http://localhost:8000/tasks/{task_id}/escalate \
  -H "Content-Type: application/json" \
  -d '{
    "reason": "Critical compliance deadline approaching, needs senior attention"
  }'
```

### 8. View Metrics

```bash
curl http://localhost:8000/metrics
```

**Response**:
```json
{
  "total_tasks": 15,
  "by_status": {
    "assigned": 5,
    "in_progress": 4,
    "pending_validation": 2,
    "verified": 3,
    "escalated": 1
  },
  "overdue_count": 1,
  "overdue_task_ids": ["..."]
}
```

---

## 🔄 Task Lifecycle

```
                    ┌─────────────┐
  MAP Ingested ────▶│  Assigned   │
                    └──────┬──────┘
                           │ POST /tasks/{id}/start
                    ┌──────▼──────┐
                    │ In Progress │
                    └──────┬──────┘
                           │ POST /tasks/{id}/complete
                    ┌──────▼──────────────┐
                    │ Pending Validation  │
                    └──────┬──────────────┘
                           │ POST /tasks/{id}/validation-result
                    ┌──────▼──────┐
               ┌────│   Result?   │────┐
               │    └─────────────┘    │
          passed│                      │failed
        ┌───────▼───────┐    ┌────────▼────────┐
        │   Verified    │    │  Failed Audit   │
        │  (Complete!)  │    └────────┬────────┘
        └───────────────┘             │ auto-escalation
                              ┌───────▼───────┐
                              │   Escalated   │
                              └───────────────┘
```

---

## 📂 Project Structure

```
org_orchestrator/
│
├── app/
│   ├── main.py                    # FastAPI entry point with lifespan
│   ├── database.py                # Async SQLAlchemy engine & session
│   │
│   ├── config/
│   │   ├── settings.py            # Pydantic settings (env vars)
│   │   └── org_hierarchy.py       # Mock org chart + routing table
│   │
│   ├── models/
│   │   ├── base.py                # SQLAlchemy declarative base
│   │   ├── task.py                # Task model
│   │   ├── audit_log.py           # AuditLog model
│   │   ├── department.py          # Department model
│   │   ├── manager.py             # Manager model
│   │   └── escalation_event.py    # EscalationEvent model
│   │
│   ├── schemas/
│   │   ├── map_schema.py          # MAP ingestion request
│   │   ├── task_schema.py         # Task response + list + query params
│   │   ├── validation_schema.py   # Auto-Auditor validation payload
│   │   └── escalation_schema.py   # Manual escalation request
│   │
│   ├── routers/
│   │   ├── maps.py                # POST /maps/ingest
│   │   ├── tasks.py               # Task CRUD + lifecycle endpoints
│   │   └── health.py              # /health + /metrics
│   │
│   ├── services/
│   │   ├── router_service.py      # Task routing engine (rule-based)
│   │   ├── task_service.py        # Task CRUD + lifecycle logic
│   │   ├── notification_service.py # Simulated notifications
│   │   └── webhook_service.py     # Outbound webhook events
│   │
│   ├── orchestration/
│   │   ├── orchestrator.py        # Central orchestration façade
│   │   └── deadline_watcher.py    # Background overdue scanner
│   │
│   ├── escalation/
│   │   └── escalation_service.py  # Escalation logic
│   │
│   ├── audit/
│   │   └── audit_service.py       # Audit trail utilities
│   │
│   └── utils/
│       ├── events.py              # In-process event bus
│       └── helpers.py             # Misc utility functions
│
├── tests/
│   ├── conftest.py                # Async test fixtures
│   ├── test_maps.py               # MAP ingestion tests
│   ├── test_tasks.py              # Task lifecycle tests
│   └── test_health.py             # Health/metrics tests
│
├── requirements.txt
├── Dockerfile
├── .env.example
└── README.md
```

---

## 🏢 Organizational Routing Table

| Category | Department | Manager |
|----------|------------|---------|
| `cybersecurity` | IT Security | Arjun Mehta |
| `kyc`, `aml`, `regulatory_reporting` | Compliance Team | Neha Verma |
| `hr_policy`, `employee_training` | Human Resources | Sunita Rao |
| `fraud_monitoring`, `operational_risk` | Risk Operations | Karan Gupta |
| `financial_reporting`, `capital_adequacy` | Finance | Anand Bose |
| `data_protection`, `data_privacy` | Data Governance | Lakshmi Krishnan |
| `legal`, `litigation` | Legal | Amit Deshpande |
| `operations`, `business_continuity` | Operations | Sneha Patil |

> Unknown categories default to **Compliance Team**.

---

## 🧪 Running Tests

```bash
pip install pytest pytest-asyncio httpx
pytest tests/ -v
```

---

## 🔮 Future Scalability

| Feature | Description |
|---------|-------------|
| **ML Routing** | Replace `RuleBasedRouter` with an ML classifier (interface already defined via `TaskRouter` Protocol) |
| **PostgreSQL** | Change `DATABASE_URL` in `.env` to `postgresql+asyncpg://...` |
| **Redis Caching** | Enable `REDIS_ENABLED=true` for task caching and pub/sub |
| **Real Webhooks** | Enable `WEBHOOK_ENABLED=true` + implement httpx POST in webhook_service |
| **Celery/ARQ Workers** | Replace background asyncio task with distributed worker queue |
| **Alembic Migrations** | `alembic init alembic` then generate migrations from models |
| **JWT Auth** | Add OAuth2/JWT middleware for API authentication |
| **Multi-tenancy** | Add `org_id` to all models for multi-bank support |
| **Event Sourcing** | Audit log is already immutable — extend to full event sourcing |

---

## 📜 License

Internal use — Compliance Management Platform.
]]>

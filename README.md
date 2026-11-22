# ⚡ FlowPilot AI — Multi-Agent AI Business Automation Platform

[![CI/CD Pipeline](https://github.com/flowpilot-ai/flowpilot/actions/workflows/ci.yml/badge.svg)](https://github.com/flowpilot-ai/flowpilot/actions)
[![License: MIT](https://img.shields.io/badge/License-MIT-blue.svg)](LICENSE)
[![Python 3.11+](https://img.shields.io/badge/python-3.11+-blue.svg)](https://www.python.org/downloads/)
[![React 18](https://img.shields.io/badge/react-18.3-cyan.svg)](https://react.dev/)
[![LangGraph](https://img.shields.io/badge/LangGraph-1.2-purple.svg)](https://langchain-ai.github.io/langgraph/)

> **FlowPilot AI** is an intelligent business automation platform where multiple specialized AI agents collaborate through **LangGraph** to execute mission-critical operations across enterprise SaaS platforms (Gmail, Google Calendar, HubSpot CRM, and Slack).
> 
> Businesses submit instructions in natural language. FlowPilot decomposes the request into a directed acyclic execution plan (DAG), delegates tasks to specialized agents, executes permitted actions, and **pauses deterministically at Human-in-the-Loop (HITL) approval gates** before performing high-impact operations.

---

## 🏛️ System Architecture

```mermaid
graph TD
    subgraph Presentation Layer
        UI["React 18 + TypeScript + Vite Dashboard"]
        FlowBuilder["React Flow Visual Workflow Builder"]
        ApprovalCenter["Human-in-the-Loop Approval Center"]
        AnalyticsDashboard["Real-time Recharts Analytics"]
    end

    subgraph API & Gateway Layer
        DRF["Django REST Framework /api/v1/"]
        JWTAuth["JWT Authentication & Multi-Tenant RBAC"]
        AuditLogger["Sanitized Audit & Usage Logger"]
    end

    subgraph Multi-Agent AI Orchestration Layer
        Supervisor["LangGraph Supervisor Agent (Planner)"]
        EmailAgent["Email Agent (Gmail)"]
        CRMAgent["CRM Agent (HubSpot)"]
        CalendarAgent["Calendar Agent (Google Calendar)"]
        TaskAgent["Task Agent (Internal Tasks)"]
        Verifier["Verification Agent (Receipt Auditor)"]
        HITL["Human Approval Interrupt Gate"]
        Checkpointer[("LangGraph Checkpoint Store")]
    end

    subgraph External Integrations & Adapters
        GmailAdapt["Gmail OAuth2 Service"]
        CalendarAdapt["Google Calendar Service"]
        HubSpotAdapt["HubSpot CRM Service"]
        SlackAdapt["Slack API Service"]
        SandboxEngine["High-Fidelity Sandbox Adapters"]
    end

    subgraph Persistence Layer
        Postgres[("PostgreSQL Relational DB")]
        Redis[("Redis Cache & Message Broker")]
        VectorStore[("Document Chunks / RAG Store")]
    end

    UI --> DRF
    FlowBuilder --> DRF
    ApprovalCenter --> DRF
    AnalyticsDashboard --> DRF

    DRF --> JWTAuth
    DRF --> Supervisor

    Supervisor --> EmailAgent
    Supervisor --> CRMAgent
    Supervisor --> CalendarAgent
    Supervisor --> TaskAgent
    Supervisor --> HITL
    Supervisor --> Verifier
    Supervisor --> Checkpointer

    EmailAgent --> GmailAdapt
    CalendarAgent --> CalendarAdapt
    CRMAgent --> HubSpotAdapt
    TaskAgent --> SlackAdapt

    GmailAdapt --> SandboxEngine
    CalendarAdapt --> SandboxEngine
    HubSpotAdapt --> SandboxEngine

    DRF --> Postgres
    DRF --> Redis
    Checkpointer --> Postgres
```

---

## 🚀 Key Features

1. **Autonomous Task Decomposition**: High-level natural-language instructions (e.g., *"Find all customers who complained about delayed orders, check their CRM records, prepare apology emails and schedule follow-up meetings"*) are parsed by the Supervisor Agent into a stateful dependency plan.
2. **Specialized Multi-Agent Collective**:
   - **Supervisor Agent**: Central planner, routing controller, failure handler, and executive report synthesizer.
   - **Email Agent**: Gmail integration; retrieves complaints, classifies urgency/sentiment, extracts order IDs, drafts apologies, and sends approved emails.
   - **CRM Agent**: HubSpot CRM integration; cross-references contacts, enriches customer profiles with lifetime value (LTV) and VIP tiers, and records activity logs.
   - **Calendar Agent**: Google Calendar integration; queries team availability, suggests conflict-free meeting slots, and creates confirmed invitations.
   - **Task Agent**: Tracks business tasks, assigns logistics investigations, sets deadlines, and summarizes action item progress.
   - **Verification Agent**: The zero-trust gatekeeper; validates all agent outputs, reconciles external transaction receipts, and prevents false success reporting.
3. **Deterministic Human-in-the-Loop (HITL) Gates**:
   - Outbound emails, calendar bookings, and CRM mutations pause the LangGraph state machine.
   - Operations managers review proposed payloads with diff inspection.
   - Actions can be **Approved**, **Rejected**, or **Edited & Approved** before the workflow resumes.
4. **Multi-Tenant Organization Isolation**:
   - Strict organization-level scoping across all database models, API views, and agent memory.
   - Role-Based Access Control (RBAC): `ADMIN`, `MANAGER`, `EMPLOYEE`.
5. **High-Fidelity Sandbox Adapters**:
   - Out-of-the-box development and testing with realistic complaint scenarios without requiring third-party API credentials upfront (complying with Rule 19).
   - AES-GCM-256 encryption for all OAuth access and refresh tokens.
6. **Real-Time Analytics & Audit Trail**:
   - Token consumption, cost tracking, execution durations, and estimated business hours saved computed from actual database records.

---

## 🛠️ Technology Stack

| Layer | Technologies |
|---|---|
| **Frontend** | React 18, TypeScript, Vite, Tailwind CSS, Lucide React, Recharts |
| **Backend** | Python 3.11+, Django 5, Django REST Framework, SimpleJWT, Celery, Redis |
| **AI Framework** | LangGraph, LangChain Core, OpenAI API (`gpt-4o`), Pydantic v2 |
| **Database** | PostgreSQL (with SQLite zero-dependency fallback for local tests) |
| **Integrations** | Gmail API, Google Calendar API, HubSpot CRM, Slack API |
| **Infrastructure** | Docker, Docker Compose, Nginx, GitHub Actions |

---

## ⚡ Quickstart Guide

### 1. Clone & Configure Environment

```bash
git clone https://github.com/flowpilot-ai/flowpilot.git
cd flowpilot

# Copy environment configuration
cp .env.example .env
```

### 2. Run with Docker Compose

```bash
docker compose up -d --build
```

Access the application:
- **Frontend Dashboard**: [http://localhost:5173](http://localhost:5173)
- **Django REST API**: [http://localhost:8000/api/v1/](http://localhost:8000/api/v1/)
- **Django Admin**: [http://localhost:8000/admin/](http://localhost:8000/admin/)

---

## 💻 Local Development Setup (Without Docker)

### Backend Setup

```bash
# 1. Create and activate virtual environment
python -m venv .venv
source .venv/bin/activate  # On Windows: .venv\Scripts\activate

# 2. Install requirements
pip install -r backend/requirements/dev.txt

# 3. Apply database migrations & seed demonstration data
python backend/manage.py migrate
python backend/manage.py seed_demo_data

# 4. Start the Django API server
python backend/manage.py runserver 0.0.0.0:8000
```

Default credentials seeded:
- **Admin**: `admin@flowpilot.ai` / `FlowPilot2026!`
- **Manager**: `manager@flowpilot.ai` / `FlowPilot2026!`

### Frontend Setup

```bash
cd frontend
npm install
npm run dev
```

The frontend will start at `http://localhost:5173`.

---

## 🧪 Running Automated Tests

Run the complete test suite verifying the end-to-end multi-agent workflow, authentication, API endpoints, and data isolation:

```bash
# Set PYTHONPATH to include project root and backend
export PYTHONPATH=".:./backend"  # On Windows: $env:PYTHONPATH = ".;./backend"

# Run tests
python -m pytest tests/ -v
```

Test coverage includes:
- `tests/test_e2e_ai_workflow.py`: End-to-end customer complaint resolution, CRM lookup, apology drafting, approval interrupt, manager authorization, approved email dispatch, calendar booking, and verification receipt audit.
- `tests/test_auth_and_orgs.py`: User registration, JWT issuance, organization memberships, and `/auth/me/`.
- `tests/test_api_endpoints.py`: REST endpoints for agents, workflows, approvals, integrations, analytics, and knowledge search.
- `tests/test_security_isolation.py`: Cross-organization tenant isolation tests.

---

## 📄 License

FlowPilot AI is open-source software licensed under the [MIT License](LICENSE).

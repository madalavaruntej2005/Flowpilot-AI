# FlowPilot AI - System Architecture

FlowPilot AI is a production-oriented multi-agent business automation platform engineered to decompose high-level business intents into coordinated, verifiable, and human-supervised operational workflows across enterprise SaaS systems (Gmail, Google Calendar, HubSpot, Slack).

---

## 1. High-Level Architectural Layers

```mermaid
graph TD
    subgraph Presentation Layer
        UI[React 18 + TypeScript + Vite Dashboard]
        FlowBuilder[React Flow Workflow Builder]
        ApprovalCenter[Approval Center & Review Modal]
        MonitoringPane[Live Execution Monitor]
    end

    subgraph API & Gateway Layer
        DRF[Django REST Framework /api/v1/]
        AuthService[JWT & RBAC Authorization]
        EventStream[SSE / WebSocket Event Stream]
    end

    subgraph AI Orchestration Layer
        Supervisor[LangGraph Supervisor Agent]
        EmailAgent[Email Agent]
        CRMAgent[CRM Agent]
        CalendarAgent[Calendar Agent]
        TaskAgent[Task Agent]
        Verifier[Verification Agent]
        Checkpointer[PostgreSQL / Memory Checkpointer]
    end

    subgraph Integration Layer
        GmailAdapt[Gmail OAuth2 Service]
        CalendarAdapt[Google Calendar Service]
        HubSpotAdapt[HubSpot CRM Service]
        SlackAdapt[Slack API Service]
        SandboxEngine[High-Fidelity Sandbox Adapters]
    end

    subgraph Persistence Layer
        Postgres[(PostgreSQL Relational DB)]
        Redis[(Redis Cache & Event Broker)]
        VectorDB[(pgvector / RAG Store)]
    end

    UI --> DRF
    FlowBuilder --> DRF
    ApprovalCenter --> DRF
    MonitoringPane --> EventStream

    DRF --> AuthService
    DRF --> Supervisor
    Supervisor --> Checkpointer
    Supervisor --> EmailAgent
    Supervisor --> CRMAgent
    Supervisor --> CalendarAgent
    Supervisor --> TaskAgent
    Supervisor --> Verifier

    EmailAgent --> GmailAdapt
    CalendarAgent --> CalendarAdapt
    CRMAgent --> HubSpotAdapt
    TaskAgent --> SlackAdapt

    GmailAdapt --> SandboxEngine
    CalendarAdapt --> SandboxEngine
    HubSpotAdapt --> SandboxEngine

    DRF --> Postgres
    EventStream --> Redis
    Checkpointer --> Postgres
```

---

## 2. Core Architectural Principles

1. **Separation of Concerns**: AI orchestration via LangGraph operates independently of Django database models, bridged by an explicit service runner.
2. **Deterministic Human-in-the-Loop Interrupts**: Sensitive actions (sending emails, scheduling meetings, updating CRM records) pause the LangGraph state machine using checkpoint interrupts. Resumption requires cryptographic validation of manager approvals.
3. **Multi-Tenant Isolation**: Every database entity, vector chunk, and integration credential is scoped to an `Organization`. Cross-organization data leakage is strictly blocked at the ORM and API levels.
4. **Verifiable External Operations**: The Verification Agent validates tool responses. An action is only marked successful if confirmed by external integration responses.
5. **Zero-Trust Tool Execution**: Agents cannot access the database directly; all external write operations run through permission-checked service gateways with idempotency keys.

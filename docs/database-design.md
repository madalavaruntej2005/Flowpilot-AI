# FlowPilot AI - Database Design

FlowPilot AI uses PostgreSQL with normalized models, UUID primary keys, and organization-scoped tenancy.

---

## 1. Entity-Relationship Overview

```mermaid
erDiagram
    ORGANIZATION ||--o{ USER : contains
    ORGANIZATION ||--o{ ORGANIZATION_MEMBERSHIP : assigns
    USER ||--o{ ORGANIZATION_MEMBERSHIP : has
    ROLE ||--o{ ORGANIZATION_MEMBERSHIP : grants

    ORGANIZATION ||--o{ WORKFLOW : owns
    WORKFLOW ||--o{ WORKFLOW_NODE : defines
    WORKFLOW ||--o{ WORKFLOW_RUN : executes
    WORKFLOW_RUN ||--o{ WORKFLOW_TASK : contains
    WORKFLOW_RUN ||--o{ WORKFLOW_EXECUTION_EVENT : logs
    WORKFLOW_RUN ||--o{ APPROVAL : triggers

    APPROVAL ||--o{ APPROVAL_ACTION : contains
    APPROVAL ||--o{ APPROVAL_COMMENT : includes

    ORGANIZATION ||--o{ AGENT : configures
    AGENT ||--o{ AGENT_TOOL : equips
    AGENT ||--o{ AGENT_EXECUTION : tracks

    ORGANIZATION ||--o{ INTEGRATION : connects
    INTEGRATION ||--|| INTEGRATION_CREDENTIAL : stores
    INTEGRATION ||--o{ INTEGRATION_SYNC_LOG : records

    ORGANIZATION ||--o{ BUSINESS_TASK : manages
    BUSINESS_TASK ||--o{ TASK_ASSIGNMENT : assigns

    ORGANIZATION ||--o{ KNOWLEDGE_DOCUMENT : holds
    KNOWLEDGE_DOCUMENT ||--o{ DOCUMENT_CHUNK : splits

    ORGANIZATION ||--o{ AUDIT_LOG : audits
    ORGANIZATION ||--o{ USAGE_RECORD : meters
```

---

## 2. Key Entities & Schemas

### Organization & Access Control
- `Organization`: ID (UUID), name, slug, domain, is_active, created_at, updated_at.
- `User`: Email, full_name, password_hash, is_active, is_staff, is_superuser.
- `Role`: ADMIN, MANAGER, EMPLOYEE.
- `OrganizationMembership`: user, organization, role, joined_at.

### Multi-Agent Management
- `Agent`: ID, organization, name, agent_type (`SUPERVISOR`, `EMAIL`, `CRM`, `CALENDAR`, `TASK`, `VERIFICATION`), description, system_prompt, model_name, temperature, is_active.
- `AgentTool`: agent, name, tool_type, description, requires_approval, config.
- `AgentExecution`: agent, workflow_run, status, input_payload, output_payload, prompt_tokens, completion_tokens, total_cost, execution_time_ms.

### Workflow Management
- `Workflow`: organization, name, description, trigger_type, graph_definition, is_active.
- `WorkflowRun`: workflow, organization, triggered_by, status (`PENDING`, `RUNNING`, `PAUSED_FOR_APPROVAL`, `COMPLETED`, `FAILED`, `CANCELLED`), original_request, thread_id, checkpoint_id, execution_report, started_at, completed_at.
- `WorkflowTask`: workflow_run, agent, task_name, status, input_data, output_data, error_details.
- `WorkflowExecutionEvent`: workflow_run, event_type, message, metadata, timestamp.

### Human-in-the-Loop Approvals
- `Approval`: organization, workflow_run, agent_name, action_type (`SEND_EMAIL`, `SCHEDULE_MEETING`, `UPDATE_CRM`, `SLACK_BROADCAST`), risk_level (`LOW`, `MEDIUM`, `HIGH`, `CRITICAL`), status (`PENDING`, `APPROVED`, `REJECTED`, `EDITED_AND_APPROVED`), payload, proposed_changes, approved_by, approved_at.
- `ApprovalAction`: approval, decision, comments, modified_payload.

### Integrations
- `Integration`: organization, provider (`GMAIL`, `GOOGLE_CALENDAR`, `HUBSPOT`, `SLACK`), account_email, is_connected, health_status (`HEALTHY`, `DEGRADED`, `DISCONNECTED`), last_synced_at.
- `IntegrationCredential`: integration, encrypted_access_token, encrypted_refresh_token, token_expiry, scopes.

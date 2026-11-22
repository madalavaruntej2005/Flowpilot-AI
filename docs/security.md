# FlowPilot AI - Security & Authorization Architecture

Security is built into FlowPilot AI as a first-class citizen at every architectural boundary.

---

## 1. Multi-Tenant Organization Isolation

- **Scoped Models**: Every query is filtered through `organization_id`.
- **Cross-Tenant Prevention**: Users cannot access workflows, approvals, integration credentials, or knowledge documents outside their active organization.
- **Role-Based Access Control (RBAC)**:
  - `ADMIN`: Full management of organization, user invitations, integration connections, agent configurations, and approval override.
  - `MANAGER`: Create and trigger workflows, review and approve sensitive actions, assign tasks, inspect execution traces.
  - `EMPLOYEE`: Trigger authorized workflows, view permitted workflow results, complete assigned business tasks.

---

## 2. Zero-Trust AI Execution & Tool Authorization

- **No Direct DB Access**: AI agents are completely isolated from the database. All tool executions route through a sandboxed Tool Execution Layer.
- **Approval Enforcement**: Read-only tools execute automatically with tenant scoping. Write operations (`send_email`, `create_meeting`, `update_contact`, `delete_record`) are intercepted by the system.
- **Idempotency**: All external mutating tool calls require a cryptographically unique `idempotency_key` generated from `workflow_id:step_id:payload_hash` to protect against duplicate execution.

---

## 3. Cryptography & Credential Storage

- **Token Encryption**: Third-party OAuth tokens and secrets are encrypted at rest using AES-GCM-256 with the application `ENCRYPTION_KEY`.
- **Sanitized Logging**: All workflow logs, execution events, and error traces strip authorization headers, OAuth bearer tokens, and customer personal identifiable numbers (PII/secrets) before persistence.

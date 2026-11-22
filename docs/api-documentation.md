# FlowPilot AI - REST API Documentation

All API endpoints are versioned under `/api/v1/`. JSON is used for all request and response payloads.
Authentication is performed via Bearer JWT tokens in the `Authorization` header (`Bearer <token>`).

---

## Endpoints Summary

### Authentication (`/api/v1/auth/`)
- `POST /register/` - Register a new user and bootstrap their default organization.
- `POST /login/` - Authenticate with email/password; returns JWT access & refresh tokens.
- `POST /token/refresh/` - Refresh expired access token.
- `GET /me/` - Get current user profile and active organization memberships.

### Organizations (`/api/v1/organizations/`)
- `GET /` - List organizations the user belongs to.
- `POST /` - Create a new organization.
- `GET /{id}/` - Get organization details.
- `PATCH /{id}/` - Update organization settings.
- `GET /{id}/members/` - List organization members and roles.

### Agents (`/api/v1/agents/`)
- `GET /` - List all configured agents in the active organization.
- `POST /` - Create or customize an agent.
- `GET /{id}/` - Retrieve agent details, configuration, and execution statistics.
- `PATCH /{id}/` - Update agent system prompt or model parameters.
- `POST /{id}/enable/` - Enable agent.
- `POST /{id}/disable/` - Disable agent.

### Workflows & Execution (`/api/v1/workflows/`, `/api/v1/workflow-runs/`)
- `GET /workflows/` - List organization workflows.
- `POST /workflows/` - Create a workflow definition.
- `GET /workflows/{id}/` - Retrieve workflow graph and config.
- `POST /workflows/{id}/run/` - Trigger an execution with natural-language prompt or structured input.
- `GET /workflow-runs/` - List workflow execution runs.
- `GET /workflow-runs/{id}/` - Get execution run details, state, and timeline.
- `POST /workflow-runs/{id}/cancel/` - Cancel an active workflow.
- `POST /workflow-runs/{id}/resume/` - Resume an interrupted or paused workflow.

### Approvals (`/api/v1/approvals/`)
- `GET /` - List pending and historical approvals.
- `GET /{id}/` - Retrieve approval details with diff and risk assessment.
- `POST /{id}/approve/` - Approve requested action and resume workflow.
- `POST /{id}/reject/` - Reject requested action with rejection reason.
- `POST /{id}/edit-and-approve/` - Edit payload (e.g., email text or meeting slot) and approve.

### Integrations (`/api/v1/integrations/`)
- `GET /` - List status of all integrations (Gmail, Calendar, HubSpot, Slack).
- `POST /{provider}/connect/` - Initiate OAuth handshake or API key connection.
- `GET /{provider}/callback/` - OAuth callback listener.
- `POST /{id}/disconnect/` - Revoke tokens and disconnect integration.
- `POST /{id}/test/` - Perform health check / ping against external provider.

### Analytics & Audit (`/api/v1/analytics/`, `/api/v1/audit/`)
- `GET /analytics/overview/` - High-level metrics (workflows, agents, time saved, cost).
- `GET /analytics/workflows/` - Workflow execution trends and success rates.
- `GET /analytics/agents/` - Individual agent performance metrics.
- `GET /analytics/usage/` - Token consumption and estimated AI spend.
- `GET /audit/logs/` - Paginated immutable audit trail.

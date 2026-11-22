# FlowPilot AI - External Integrations Framework

FlowPilot AI integrates seamlessly with external enterprise platforms. Every integration adheres to:
1. Standardized OAuth 2.0 and API key auth.
2. Token encryption at rest using AES-GCM-256.
3. Automated token refresh and error handling.
4. High-Fidelity Sandbox / Mock fallback for local testing and CI/CD without real credentials.
5. Verification receipts for every mutation.

---

## Supported Providers

### 1. Gmail
- **Authentication**: Google OAuth 2.0.
- **Scopes**: `https://www.googleapis.com/auth/gmail.readonly`, `https://www.googleapis.com/auth/gmail.compose`, `https://www.googleapis.com/auth/gmail.send`.
- **Key Methods**:
  - `search_emails(query, max_results)`
  - `get_email_details(message_id)`
  - `create_email_draft(to, subject, body)`
  - `send_approved_email(to, subject, body, approval_id, idempotency_key)`

### 2. Google Calendar
- **Authentication**: Google OAuth 2.0.
- **Scopes**: `https://www.googleapis.com/auth/calendar.events`, `https://www.googleapis.com/auth/calendar.readonly`.
- **Key Methods**:
  - `get_calendar_events(time_min, time_max)`
  - `check_calendar_availability(time_min, time_max, duration_minutes)`
  - `create_meeting(summary, start_time, end_time, attendees, approval_id, idempotency_key)`
  - `update_meeting(event_id, summary, start_time, end_time)`

### 3. HubSpot CRM
- **Authentication**: HubSpot OAuth 2.0 or Private App Access Token.
- **Scopes**: `crm.objects.contacts.read`, `crm.objects.contacts.write`, `crm.objects.companies.read`.
- **Key Methods**:
  - `search_contacts(query, email)`
  - `get_contact_details(contact_id)`
  - `search_companies(domain, name)`
  - `update_contact(contact_id, properties, approval_id)`
  - `create_crm_activity(contact_id, activity_type, note)`

### 4. Slack
- **Authentication**: Slack OAuth 2.0 (Bot User).
- **Scopes**: `chat:write`, `channels:read`, `users:read`.
- **Key Methods**:
  - `send_message(channel, text, blocks)`
  - `send_approval_request_notification(channel, approval_id, summary)`
  - `send_workflow_completed_notification(channel, workflow_id, report)`

---

## Sandbox & Mock Mode
When credentials are not configured in `.env`, the integration layer automatically operates in **Sandbox Mode**.
- In Sandbox Mode, adapters emulate actual provider latency and data structures, populating realistic customer scenarios (e.g., Alice Smith with delayed order complaint, Bob Lee with shipping escalation).
- Actions performed in Sandbox Mode return realistic transaction IDs (`mock-gmail-msg-101`, `mock-cal-evt-202`) and are explicitly labeled in execution metadata to prevent false claims.

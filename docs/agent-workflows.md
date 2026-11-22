# FlowPilot AI - Multi-Agent Workflows & LangGraph Execution

FlowPilot AI implements a stateful, cyclic multi-agent graph powered by **LangGraph**. The workflow enforces task decomposition, concurrent execution where appropriate, verification gates, and deterministic human-in-the-loop approval interrupts.

---

## 1. Multi-Agent Interaction Sequence

```mermaid
sequenceDiagram
    autonumber
    actor User as Business Manager
    participant Sup as Supervisor Agent
    participant Email as Email Agent
    participant CRM as CRM Agent
    participant Cal as Calendar Agent
    participant Appr as Approval Gate (Human-in-the-Loop)
    participant Verif as Verification Agent
    participant Int as External Integrations (Gmail/HubSpot/Calendar)

    User->>Sup: "Find customers who complained about delayed orders, check CRM, prepare apology emails, schedule follow-ups"
    Note over Sup: Analyzes intent, creates Execution Plan with dependencies
    Sup->>Email: Search complaints & extract order details
    Email->>Int: search_emails(query="delayed order complaint")
    Int-->>Email: 2 Customer emails returned
    Email-->>Sup: Extracted: Alice Smith (Ord#101), Bob Lee (Ord#102)

    par CRM Lookup & Calendar Check
        Sup->>CRM: Lookup customer profile & order history
        CRM->>Int: search_contacts & get_customer_history
        Int-->>CRM: Customer records & VIP statuses
        CRM-->>Sup: CRM context returned

        Sup->>Cal: Check team availability for follow-up slots
        Cal->>Int: check_calendar_availability(range="next 48h")
        Int-->>Cal: Available slots: Tomorrow 10:00 AM, 2:00 PM
        Cal-->>Sup: Suggested meeting slots
    end

    Sup->>Email: Prepare apology draft with specific VIP credits
    Email-->>Sup: Generated email drafts for Alice & Bob
    Sup->>Cal: Prepare calendar invite payloads
    Cal-->>Sup: Generated meeting invitations

    Note over Sup,Appr: High-impact actions detected: [SEND_EMAIL, CREATE_MEETING]
    Sup->>Appr: Interrupt LangGraph execution; emit ApprovalRequest
    Appr-->>User: Display proposed emails, CRM updates, meeting slots for review

    User->>Appr: Manager reviews & clicks "Approve"
    Appr->>Sup: Resume thread with approval confirmation

    Sup->>Email: Execute approved email send
    Email->>Int: send_approved_email(idempotency_key, payload)
    Int-->>Email: Message-ID confirmation

    Sup->>Cal: Execute approved calendar invite
    Cal->>Int: create_meeting(idempotency_key, payload)
    Int-->>Cal: Event-ID confirmation

    Sup->>Verif: Validate all external outputs & receipts
    Verif->>Int: Reconcile action receipts
    Verif-->>Sup: Verification confirmed: 0 errors, 2 emails sent, 2 invites created

    Sup->>User: Synthesize final comprehensive executive report
```

---

## 2. Graph Nodes & Conditional Routing

1. **`supervisor_node`**: Formulates or updates the shared `WorkflowState.execution_plan`, evaluating finished subtasks and selecting the next agent.
2. **`email_node`**: Executes read or draft email tools; sets `approval_required=True` if proposing an outbound send.
3. **`crm_node`**: Reads contact data or proposes contact tag updates.
4. **`calendar_node`**: Resolves free slots or drafts meeting invites.
5. **`task_node`**: Manages internal team tasks and follow-up deadlines.
6. **`approval_node`**: An explicit pause/interrupt gate. Checks if all proposed write operations have valid approval stamps. If not, interrupts the graph.
7. **`verification_node`**: Inspects tool return payloads, ensuring HTTP 200/201 and valid provider transaction IDs.
8. **`final_report_node`**: Generates a natural-language executive report detailing what took place, verified receipts, and follow-up actions.

import time
from typing import Dict, Any, List
from ai_engine.schemas.state import AgentResult, ToolCallRecord
from ai_engine.tools.email_tools import (
    search_emails_tool,
    get_email_details_tool,
    classify_email_tool,
    extract_customer_information_tool,
    create_email_draft_tool,
    send_approved_email_tool
)

class EmailAgent:
    """
    Email Agent: Specializes in Gmail interactions, retrieval, classification,
    customer extraction, draft preparation, and approved email delivery.
    """
    def __init__(self, name: str = "Email Agent"):
        self.name = name

    def execute(self, workflow_id: str, task_id: str, action: str, params: Dict[str, Any]) -> AgentResult:
        start_time = time.time()
        tool_calls: List[ToolCallRecord] = []
        result_data: Dict[str, Any] = {}
        approval_required = False
        proposed_action = None

        if action == "find_customer_complaints":
            query = params.get("query", "delayed order complaint")
            rec1 = search_emails_tool(query=query)
            tool_calls.append(rec1)
            emails = rec1.result.get("emails", [])

            extracted_customers = []
            for email in emails:
                details_rec = get_email_details_tool(email["id"])
                tool_calls.append(details_rec)
                email_details = details_rec.result

                class_rec = classify_email_tool(email_details.get("subject", ""), email_details.get("body", ""))
                tool_calls.append(class_rec)

                info_rec = extract_customer_information_tool(
                    body=email_details.get("body", ""),
                    sender=email_details.get("from", "")
                )
                tool_calls.append(info_rec)
                info = info_rec.result
                info["message_id"] = email["id"]
                info["classification"] = class_rec.result
                extracted_customers.append(info)

            result_data = {
                "customers": extracted_customers,
                "total_complaints": len(extracted_customers)
            }

        elif action == "prepare_apology_drafts":
            customers = params.get("customers", [])
            meeting_slots = params.get("meeting_slots", [])
            drafts = []

            for cust in customers:
                name = cust.get("customer_name", "Valued Customer")
                email = cust.get("customer_email", "")
                order_id = cust.get("order_id", "your order")
                slot_info = meeting_slots[0].get("display", "Tomorrow at 10:00 AM EST") if meeting_slots else "Tomorrow at 10:00 AM EST"

                subject = f"FlowPilot Sincere Apology & Update regarding Order #{order_id}"
                body = (
                    f"Dear {name},\n\n"
                    f"We sincerely apologize for the unacceptable delay regarding your order #{order_id}. "
                    "We have escalated your case directly to our executive support team. "
                    "As a gesture of goodwill, we have credited your account and would like to meet with you "
                    f"briefly to discuss how we can restore your complete confidence.\n\n"
                    f"Proposed Follow-up Meeting: {slot_info}\n\n"
                    "Please let us know if this time works or if you prefer an alternate slot.\n\n"
                    "Sincerely,\nExecutive Escalations Team\nFlowPilot AI Operations"
                )

                draft_rec = create_email_draft_tool(to=email, subject=subject, body=body)
                tool_calls.append(draft_rec)
                drafts.append(draft_rec.result)

            result_data = {"drafts": drafts}
            approval_required = True
            proposed_action = {
                "action_type": "SEND_EMAIL",
                "risk_level": "HIGH",
                "drafts": drafts
            }

        elif action == "send_approved_emails":
            drafts = params.get("drafts", [])
            approved_actions = params.get("approved_actions", [])
            sent_receipts = []

            for draft in drafts:
                approval_id = params.get("approval_id", "appr-default")
                idempotency_key = f"{workflow_id}:{task_id}:{draft.get('to')}"
                send_rec = send_approved_email_tool(
                    to=draft.get("to"),
                    subject=draft.get("subject"),
                    body=draft.get("body"),
                    approval_id=approval_id,
                    idempotency_key=idempotency_key
                )
                tool_calls.append(send_rec)
                sent_receipts.append(send_rec.result)

            result_data = {
                "sent_emails": sent_receipts,
                "sent_count": len(sent_receipts)
            }

        duration = time.time() - start_time
        return AgentResult(
            workflow_id=workflow_id,
            agent_name=self.name,
            task_id=task_id,
            status="SUCCESS",
            result=result_data,
            execution_time=duration,
            tool_calls=tool_calls,
            approval_required=approval_required,
            proposed_action=proposed_action
        )

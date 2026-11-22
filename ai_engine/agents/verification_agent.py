import time
from typing import Dict, Any, List
from ai_engine.schemas.state import AgentResult, ToolCallRecord
from ai_engine.tools.verification_tools import (
    validate_agent_output_tool,
    verify_external_action_tool,
    check_compliance_tool
)

class VerificationAgent:
    """
    Verification Agent: The safety and audit gatekeeper.
    Validates agent outputs, verifies that external provider action receipts
    confirm real operation completion, and guards against false success reports.
    """
    def __init__(self, name: str = "Verification Agent"):
        self.name = name

    def execute(self, workflow_id: str, task_id: str, action: str, params: Dict[str, Any]) -> AgentResult:
        start_time = time.time()
        tool_calls: List[ToolCallRecord] = []
        errors: List[str] = []
        verified_receipts: List[Dict[str, Any]] = []

        if action == "verify_execution":
            sent_emails = params.get("sent_emails", [])
            created_meetings = params.get("created_meetings", [])

            # Verify email delivery receipts
            for email in sent_emails:
                receipt_id = email.get("receipt_id")
                rec = verify_external_action_tool(
                    receipt_id=receipt_id,
                    action_type="SEND_EMAIL",
                    provider_mode=email.get("provider_mode", "SANDBOX")
                )
                tool_calls.append(rec)
                if not rec.result.get("is_confirmed"):
                    errors.append(f"Unconfirmed email delivery receipt: {receipt_id}")
                else:
                    verified_receipts.append(rec.result)

            # Verify calendar invite receipts
            for meeting in created_meetings:
                event_id = meeting.get("event_id")
                rec = verify_external_action_tool(
                    receipt_id=event_id,
                    action_type="SCHEDULE_MEETING",
                    provider_mode=meeting.get("provider_mode", "SANDBOX")
                )
                tool_calls.append(rec)
                if not rec.result.get("is_confirmed"):
                    errors.append(f"Unconfirmed calendar event receipt: {event_id}")
                else:
                    verified_receipts.append(rec.result)

        duration = time.time() - start_time
        return AgentResult(
            workflow_id=workflow_id,
            agent_name=self.name,
            task_id=task_id,
            status="SUCCESS" if not errors else "FAILED",
            result={
                "is_verified": len(errors) == 0,
                "verified_receipts_count": len(verified_receipts),
                "verified_receipts": verified_receipts,
            },
            errors=errors,
            execution_time=duration,
            tool_calls=tool_calls
        )

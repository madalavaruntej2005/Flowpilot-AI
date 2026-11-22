import time
from typing import Dict, Any, List
from ai_engine.schemas.state import AgentResult, ToolCallRecord
from ai_engine.tools.calendar_tools import (
    check_calendar_availability_tool,
    suggest_meeting_slots_tool,
    create_meeting_tool
)

class CalendarAgent:
    """
    Calendar Agent: Manages team calendar availability and schedules
    confirmed meetings with customers.
    """
    def __init__(self, name: str = "Calendar Agent"):
        self.name = name

    def execute(self, workflow_id: str, task_id: str, action: str, params: Dict[str, Any]) -> AgentResult:
        start_time = time.time()
        tool_calls: List[ToolCallRecord] = []
        result_data: Dict[str, Any] = {}
        approval_required = False
        proposed_action = None

        if action == "find_available_slots":
            avail_rec = check_calendar_availability_tool(duration_minutes=30)
            tool_calls.append(avail_rec)
            slots = avail_rec.result.get("available_slots", [])
            result_data = {"available_slots": slots}

        elif action == "propose_follow_up_meetings":
            customers = params.get("customers", [])
            avail_rec = check_calendar_availability_tool(duration_minutes=30)
            tool_calls.append(avail_rec)
            slots = avail_rec.result.get("available_slots", [])

            proposals = []
            for idx, cust in enumerate(customers):
                slot = slots[idx % len(slots)] if slots else {}
                proposals.append({
                    "customer_name": cust.get("customer_name"),
                    "customer_email": cust.get("customer_email"),
                    "slot": slot,
                    "summary": f"FlowPilot Account Resolution: {cust.get('customer_name')}"
                })

            result_data = {"meeting_proposals": proposals}
            approval_required = True
            proposed_action = {
                "action_type": "SCHEDULE_MEETING",
                "risk_level": "MEDIUM",
                "meetings": proposals
            }

        elif action == "create_approved_meetings":
            proposals = params.get("meetings", [])
            created_meetings = []
            for prop in proposals:
                slot = prop.get("slot", {})
                attendees = [prop.get("customer_email"), "support@flowpilot.ai"]
                idempotency_key = f"{workflow_id}:{task_id}:{prop.get('customer_email')}"
                meet_rec = create_meeting_tool(
                    summary=prop.get("summary", "Resolution Meeting"),
                    start_time=slot.get("start", ""),
                    end_time=slot.get("end", ""),
                    attendees=attendees,
                    approval_id=params.get("approval_id", "appr-default"),
                    idempotency_key=idempotency_key
                )
                tool_calls.append(meet_rec)
                created_meetings.append(meet_rec.result)

            result_data = {"created_meetings": created_meetings}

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

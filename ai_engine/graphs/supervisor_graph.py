from typing import TypedDict, List, Dict, Any, Optional
from langgraph.graph import StateGraph, END
from langgraph.checkpoint.memory import MemorySaver

from ai_engine.agents.supervisor import SupervisorAgent
from ai_engine.agents.email_agent import EmailAgent
from ai_engine.agents.crm_agent import CRMAgent
from ai_engine.agents.calendar_agent import CalendarAgent
from ai_engine.agents.task_agent import TaskAgent
from ai_engine.agents.verification_agent import VerificationAgent

class FlowState(TypedDict):
    workflow_id: str
    organization_id: str
    user_id: Optional[str]
    original_request: str
    execution_plan: List[Dict[str, Any]]
    current_step: int
    task_results: Dict[str, Any]
    pending_approvals: List[Dict[str, Any]]
    approved_actions: List[Dict[str, Any]]
    execution_errors: List[str]
    final_report: str
    is_paused: bool
    is_completed: bool

# Initialize agent instances
supervisor_agent = SupervisorAgent()
email_agent = EmailAgent()
crm_agent = CRMAgent()
calendar_agent = CalendarAgent()
task_agent = TaskAgent()
verification_agent = VerificationAgent()

def supervisor_planner_node(state: FlowState) -> FlowState:
    """Supervisor node: decomposes request into execution plan."""
    if not state.get("execution_plan"):
        plan_items = supervisor_agent.create_plan(state["original_request"])
        state["execution_plan"] = [item.model_dump() for item in plan_items]
        state["current_step"] = 0
    return state

def email_scan_node(state: FlowState) -> FlowState:
    """Email Agent scans complaints and extracts customer info."""
    res = email_agent.execute(
        workflow_id=state["workflow_id"],
        task_id="step-1-email-scan",
        action="find_customer_complaints",
        params={"query": "delayed order complaint"}
    )
    state["task_results"]["step-1-email-scan"] = res.model_dump()
    state["current_step"] = 1
    return state

def crm_enrich_node(state: FlowState) -> FlowState:
    """CRM Agent queries customer records in HubSpot."""
    step1_data = state["task_results"].get("step-1-email-scan", {}).get("result", {})
    customers = step1_data.get("customers", [])

    res = crm_agent.execute(
        workflow_id=state["workflow_id"],
        task_id="step-2-crm-lookup",
        action="lookup_customers",
        params={"customers": customers}
    )
    state["task_results"]["step-2-crm-lookup"] = res.model_dump()
    state["current_step"] = 2
    return state

def calendar_availability_node(state: FlowState) -> FlowState:
    """Calendar Agent checks open meeting slots."""
    res = calendar_agent.execute(
        workflow_id=state["workflow_id"],
        task_id="step-3-calendar-slots",
        action="find_available_slots",
        params={}
    )
    state["task_results"]["step-3-calendar-slots"] = res.model_dump()
    state["current_step"] = 3
    return state

def prepare_actions_node(state: FlowState) -> FlowState:
    """Prepares apology drafts and meeting proposals, triggering approval."""
    step1_data = state["task_results"].get("step-1-email-scan", {}).get("result", {})
    customers = step1_data.get("customers", [])
    step3_data = state["task_results"].get("step-3-calendar-slots", {}).get("result", {})
    slots = step3_data.get("available_slots", [])

    # Prepare email drafts
    draft_res = email_agent.execute(
        workflow_id=state["workflow_id"],
        task_id="step-4-prepare-actions",
        action="prepare_apology_drafts",
        params={"customers": customers, "meeting_slots": slots}
    )
    state["task_results"]["step-4-prepare-actions"] = draft_res.model_dump()

    # Propose meetings
    meeting_res = calendar_agent.execute(
        workflow_id=state["workflow_id"],
        task_id="step-4-prepare-meetings",
        action="propose_follow_up_meetings",
        params={"customers": customers}
    )
    state["task_results"]["step-4-prepare-meetings"] = meeting_res.model_dump()

    # Formulate approval requests
    pending = []
    drafts = draft_res.result.get("drafts", [])
    meetings = meeting_res.result.get("meeting_proposals", [])

    for idx, d in enumerate(drafts):
        meet = meetings[idx] if idx < len(meetings) else {}
        pending.append({
            "approval_id": f"appr-{state['workflow_id']}-{idx+1}",
            "agent_name": "Email & Calendar Agents",
            "action_type": "SEND_EMAIL_AND_SCHEDULE_MEETING",
            "risk_level": "HIGH",
            "customer_info": {"email": d.get("to")},
            "payload": {
                "email_draft": d,
                "meeting_proposal": meet
            },
            "proposed_changes": {
                "outbound_recipient": d.get("to"),
                "email_subject": d.get("subject"),
                "scheduled_slot": meet.get("slot", {}).get("display")
            },
            "status": "PENDING"
        })

    state["pending_approvals"] = pending
    state["is_paused"] = True
    state["current_step"] = 4
    return state

def approval_interrupt_node(state: FlowState) -> FlowState:
    """Approval Gate: checks if manager approval is present."""
    # If approved_actions is provided, clear pause flag and proceed
    if state.get("approved_actions") and len(state.get("approved_actions", [])) > 0:
        state["is_paused"] = False
        state["pending_approvals"] = []
    return state

def execute_approved_node(state: FlowState) -> FlowState:
    """Executes verified approved actions with external integrations."""
    step4_email = state["task_results"].get("step-4-prepare-actions", {}).get("result", {})
    drafts = step4_email.get("drafts", [])
    step4_meet = state["task_results"].get("step-4-prepare-meetings", {}).get("result", {})
    meetings = step4_meet.get("meeting_proposals", [])

    # Send emails
    email_res = email_agent.execute(
        workflow_id=state["workflow_id"],
        task_id="step-5-execute-approved",
        action="send_approved_emails",
        params={"drafts": drafts, "approval_id": "appr-verified"}
    )
    
    # Schedule meetings
    meet_res = calendar_agent.execute(
        workflow_id=state["workflow_id"],
        task_id="step-5-execute-meetings",
        action="create_approved_meetings",
        params={"meetings": meetings, "approval_id": "appr-verified"}
    )

    combined_res = {
        "sent_emails": email_res.result.get("sent_emails", []),
        "created_meetings": meet_res.result.get("created_meetings", [])
    }
    state["task_results"]["step-5-execute-approved"] = {
        "workflow_id": state["workflow_id"],
        "agent_name": "Email & Calendar Agents",
        "task_id": "step-5-execute-approved",
        "status": "SUCCESS",
        "result": combined_res,
        "errors": [],
        "execution_time": email_res.execution_time + meet_res.execution_time,
        "tool_calls": [tc.model_dump() for tc in email_res.tool_calls + meet_res.tool_calls],
        "approval_required": False
    }
    state["current_step"] = 5
    return state

def create_tasks_node(state: FlowState) -> FlowState:
    """Task Agent creates internal follow-up logistics tasks."""
    step1_data = state["task_results"].get("step-1-email-scan", {}).get("result", {})
    customers = step1_data.get("customers", [])

    task_res = task_agent.execute(
        workflow_id=state["workflow_id"],
        task_id="step-6-create-tasks",
        action="create_remediation_tasks",
        params={"customers": customers}
    )
    state["task_results"]["step-6-create-tasks"] = task_res.model_dump()
    state["current_step"] = 6
    return state

def verification_node(state: FlowState) -> FlowState:
    """Verification Agent verifies all transaction receipts."""
    step5_data = state["task_results"].get("step-5-execute-approved", {}).get("result", {})
    sent_emails = step5_data.get("sent_emails", [])
    created_meetings = step5_data.get("created_meetings", [])

    verif_res = verification_agent.execute(
        workflow_id=state["workflow_id"],
        task_id="step-7-verification",
        action="verify_execution",
        params={"sent_emails": sent_emails, "created_meetings": created_meetings}
    )
    state["task_results"]["step-7-verification"] = verif_res.model_dump()
    state["current_step"] = 7
    return state

def final_report_node(state: FlowState) -> FlowState:
    """Supervisor synthesizes executive report."""
    from ai_engine.schemas.state import WorkflowState as PydanticState
    # Convert state to pydantic for report synthesis
    p_state = PydanticState(
        workflow_id=state["workflow_id"],
        organization_id=state["organization_id"],
        original_request=state["original_request"],
        task_results=state["task_results"]
    )
    report = supervisor_agent.synthesize_report(p_state)
    state["final_report"] = report
    state["is_completed"] = True
    return state

def router_after_prepare(state: FlowState) -> str:
    """Routes to approval pause or continuation."""
    if state.get("is_paused"):
        return "approval_gate"
    return "execute_approved"

def router_approval_gate(state: FlowState) -> str:
    if state.get("is_paused"):
        return END
    return "execute_approved"

def build_supervisor_graph():
    """Builds and compiles the multi-agent LangGraph workflow."""
    builder = StateGraph(FlowState)

    builder.add_node("planner", supervisor_planner_node)
    builder.add_node("email_scan", email_scan_node)
    builder.add_node("crm_enrich", crm_enrich_node)
    builder.add_node("calendar_slots", calendar_availability_node)
    builder.add_node("prepare_actions", prepare_actions_node)
    builder.add_node("approval_gate", approval_interrupt_node)
    builder.add_node("execute_approved", execute_approved_node)
    builder.add_node("create_tasks", create_tasks_node)
    builder.add_node("verification", verification_node)
    builder.add_node("final_report", final_report_node)

    # Edge flow
    builder.set_entry_point("planner")
    builder.add_edge("planner", "email_scan")
    builder.add_edge("email_scan", "crm_enrich")
    builder.add_edge("crm_enrich", "calendar_slots")
    builder.add_edge("calendar_slots", "prepare_actions")

    builder.add_conditional_edges(
        "prepare_actions",
        router_after_prepare,
        {
            "approval_gate": "approval_gate",
            "execute_approved": "execute_approved"
        }
    )

    builder.add_conditional_edges(
        "approval_gate",
        router_approval_gate,
        {
            END: END,
            "execute_approved": "execute_approved"
        }
    )

    builder.add_edge("execute_approved", "create_tasks")
    builder.add_edge("create_tasks", "verification")
    builder.add_edge("verification", "final_report")
    builder.add_edge("final_report", END)

    memory_checkpointer = MemorySaver()
    graph = builder.compile(checkpointer=memory_checkpointer)
    return graph

# Global compiled graph
supervisor_workflow_graph = build_supervisor_graph()

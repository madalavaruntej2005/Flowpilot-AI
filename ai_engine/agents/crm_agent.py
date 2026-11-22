import time
from typing import Dict, Any, List
from ai_engine.schemas.state import AgentResult, ToolCallRecord
from ai_engine.tools.crm_tools import (
    search_contacts_tool,
    get_contact_details_tool,
    search_companies_tool,
    get_customer_history_tool,
    update_contact_tool,
    create_crm_activity_tool
)

class CRMAgent:
    """
    CRM Agent: Connects to HubSpot CRM to resolve customer profiles,
    company tiers, lifetime order history, and log case escalations.
    """
    def __init__(self, name: str = "CRM Agent"):
        self.name = name

    def execute(self, workflow_id: str, task_id: str, action: str, params: Dict[str, Any]) -> AgentResult:
        start_time = time.time()
        tool_calls: List[ToolCallRecord] = []
        result_data: Dict[str, Any] = {}

        if action == "lookup_customers":
            customers = params.get("customers", [])
            enriched_records = []

            for cust in customers:
                email = cust.get("customer_email", "")
                name = cust.get("customer_name", "")

                contact_rec = search_contacts_tool(query=name, email=email)
                tool_calls.append(contact_rec)
                matched = contact_rec.result.get("contacts", [])

                if matched:
                    contact_id = matched[0]["id"]
                    hist_rec = get_customer_history_tool(contact_id)
                    tool_calls.append(hist_rec)
                    enriched_records.append({
                        "customer_email": email,
                        "customer_name": name,
                        "contact_id": contact_id,
                        "company": matched[0].get("company"),
                        "tier": matched[0].get("tier"),
                        "arr": matched[0].get("arr"),
                        "history": hist_rec.result
                    })
                else:
                    enriched_records.append({
                        "customer_email": email,
                        "customer_name": name,
                        "contact_id": "hs-contact-unknown",
                        "company": "External",
                        "tier": "Standard",
                        "history": {"lifetime_value": "$0"}
                    })

            result_data = {"crm_records": enriched_records}

        elif action == "log_complaint_activity":
            records = params.get("crm_records", [])
            activities = []
            for rec in records:
                contact_id = rec.get("contact_id")
                if contact_id:
                    act_rec = create_crm_activity_tool(
                        contact_id=contact_id,
                        activity_type="ESCALATION_NOTE",
                        note=f"Automated resolution initiated for delayed order. Apology draft prepared by FlowPilot AI."
                    )
                    tool_calls.append(act_rec)
                    activities.append(act_rec.result)
            result_data = {"logged_activities": activities}

        duration = time.time() - start_time
        return AgentResult(
            workflow_id=workflow_id,
            agent_name=self.name,
            task_id=task_id,
            status="SUCCESS",
            result=result_data,
            execution_time=duration,
            tool_calls=tool_calls
        )

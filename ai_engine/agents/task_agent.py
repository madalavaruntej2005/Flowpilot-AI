import time
from typing import Dict, Any, List
from ai_engine.schemas.state import AgentResult, ToolCallRecord
from ai_engine.tools.task_tools import (
    create_task_tool,
    assign_task_tool,
    list_tasks_tool,
    generate_task_summary_tool
)

class TaskAgent:
    """
    Task Agent: Coordinates internal business tasks, team assignments,
    deadlines, and executive status summaries.
    """
    def __init__(self, name: str = "Task Agent"):
        self.name = name

    def execute(self, workflow_id: str, task_id: str, action: str, params: Dict[str, Any]) -> AgentResult:
        start_time = time.time()
        tool_calls: List[ToolCallRecord] = []
        result_data: Dict[str, Any] = {}

        if action == "create_remediation_tasks":
            customers = params.get("customers", [])
            tasks_created = []
            for cust in customers:
                name = cust.get("customer_name")
                order_id = cust.get("order_id")
                task_rec = create_task_tool(
                    title=f"Investigate warehouse fulfillment stall for {order_id} ({name})",
                    description=f"Expedite logistics carrier dispatch and confirm package delivery for {name}.",
                    priority="HIGH"
                )
                tool_calls.append(task_rec)
                assign_rec = assign_task_tool(task_id=task_rec.result["id"], assignee_email="support-lead@flowpilot.ai")
                tool_calls.append(assign_rec)
                tasks_created.append(task_rec.result)

            summary_rec = generate_task_summary_tool()
            tool_calls.append(summary_rec)
            result_data = {
                "created_tasks": tasks_created,
                "summary": summary_rec.result
            }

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

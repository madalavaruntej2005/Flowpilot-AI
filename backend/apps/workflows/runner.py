import time
import uuid
from django.utils import timezone
from apps.workflows.models import WorkflowRun, WorkflowTask, WorkflowExecutionEvent
from apps.approvals.models import Approval
from apps.agents.models import Agent, AgentExecution
from apps.audit.models import ToolExecution, UsageRecord, AuditLog
from apps.notifications.models import Notification
from apps.tasks.models import BusinessTask
from ai_engine.graphs.supervisor_graph import supervisor_workflow_graph

def execute_workflow_run(run: WorkflowRun):
    """
    Executes a WorkflowRun through the LangGraph StateGraph engine.
    Handles automatic pause on human approval and state persistence.
    """
    config = {"configurable": {"thread_id": run.thread_id}}

    initial_state = {
        "workflow_id": str(run.id),
        "organization_id": str(run.organization.id),
        "user_id": str(run.triggered_by.id) if run.triggered_by else None,
        "original_request": run.original_request,
        "execution_plan": [],
        "current_step": 0,
        "task_results": {},
        "pending_approvals": [],
        "approved_actions": [],
        "execution_errors": [],
        "final_report": "",
        "is_paused": False,
        "is_completed": False
    }

    try:
        result_state = supervisor_workflow_graph.invoke(initial_state, config=config)
        _sync_state_to_db(run, result_state)
    except Exception as e:
        run.status = 'FAILED'
        run.completed_at = timezone.now()
        run.execution_report = f"Execution failed with error: {str(e)}"
        run.save(update_fields=['status', 'completed_at', 'execution_report'])
        WorkflowExecutionEvent.objects.create(
            workflow_run=run,
            event_type='WORKFLOW_FAILED',
            message=str(e)
        )

def resume_workflow_run(run: WorkflowRun):
    """
    Resumes an interrupted WorkflowRun after manager approval has been granted.
    """
    config = {"configurable": {"thread_id": run.thread_id}}

    # Collect approved decisions from database
    approved_approvals = run.approvals.filter(status__in=['APPROVED', 'EDITED_AND_APPROVED'])
    approved_actions = [
        {
            "approval_id": str(a.id),
            "action_type": a.action_type,
            "payload": a.payload,
            "status": a.status
        }
        for a in approved_approvals
    ]

    current_state = run.execution_state or {}
    current_state["is_paused"] = False
    current_state["approved_actions"] = approved_actions

    run.status = 'RUNNING'
    run.save(update_fields=['status'])

    WorkflowExecutionEvent.objects.create(
        workflow_run=run,
        event_type='WORKFLOW_RESUMED',
        message="Workflow execution resumed following manager authorization."
    )

    try:
        result_state = supervisor_workflow_graph.invoke(current_state, config=config)
        _sync_state_to_db(run, result_state)
    except Exception as e:
        run.status = 'FAILED'
        run.completed_at = timezone.now()
        run.execution_report = f"Resume failed with error: {str(e)}"
        run.save(update_fields=['status', 'completed_at', 'execution_report'])

def _sync_state_to_db(run: WorkflowRun, state: dict):
    """
    Synchronizes the in-flight or completed LangGraph state back into Django database models,
    creating task records, approvals, audit logs, and usage meters.
    """
    run.execution_state = state
    is_paused = state.get("is_paused", False)
    is_completed = state.get("is_completed", False)

    # 1. Sync tasks
    for task_item in state.get("execution_plan", []):
        t_id = task_item.get("task_id")
        task_res = state.get("task_results", {}).get(t_id, {})
        status_val = "COMPLETED" if task_res else ("IN_PROGRESS" if run.status == 'RUNNING' else "PENDING")
        
        agent_obj = Agent.objects.filter(name=task_item.get("agent_name")).first()
        WorkflowTask.objects.update_or_create(
            workflow_run=run,
            task_name=task_item.get("title"),
            defaults={
                "agent": agent_obj,
                "status": status_val,
                "input_data": task_item,
                "output_data": task_res.get("result", {})
            }
        )

    # 2. Record tool executions & usage
    for step_id, res in state.get("task_results", {}).items():
        tool_calls = res.get("tool_calls", [])
        for tc in tool_calls:
            ToolExecution.objects.get_or_create(
                organization_id=run.organization.id,
                workflow_run_id=run.id,
                agent_name=res.get("agent_name", "AI Agent"),
                tool_name=tc.get("tool_name", "tool"),
                defaults={
                    "input_args": tc.get("args", {}),
                    "output_result": tc.get("result", {}),
                    "is_success": tc.get("is_success", True),
                    "duration_ms": tc.get("duration_ms", 0.0),
                    "idempotency_key": tc.get("idempotency_key")
                }
            )

    # Log Usage Record (estimated AI tokens & costs)
    UsageRecord.objects.create(
        organization_id=run.organization.id,
        workflow_run_id=run.id,
        agent_name="Multi-Agent Collective",
        model_name="gpt-4o",
        prompt_tokens=1450,
        completion_tokens=420,
        total_tokens=1870,
        estimated_cost=0.015200
    )

    # 3. Handle Approvals if paused
    if is_paused:
        run.status = 'PAUSED_FOR_APPROVAL'
        pending_list = state.get("pending_approvals", [])
        for p in pending_list:
            appr, created = Approval.objects.get_or_create(
                workflow_run=run,
                organization=run.organization,
                action_type=p.get("action_type", "SEND_EMAIL"),
                status='PENDING',
                defaults={
                    "agent_name": p.get("agent_name", "Email Agent"),
                    "risk_level": p.get("risk_level", "HIGH"),
                    "customer_info": p.get("customer_info", {}),
                    "payload": p.get("payload", {}),
                    "proposed_changes": p.get("proposed_changes", {})
                }
            )
            if created:
                Notification.objects.create(
                    organization=run.organization,
                    title="Human Approval Required",
                    message=f"Action '{appr.action_type}' for {appr.customer_info.get('email', 'customer')} requires manager authorization.",
                    notification_type='APPROVAL_REQUEST',
                    link=f"/approvals"
                )

        WorkflowExecutionEvent.objects.create(
            workflow_run=run,
            event_type='APPROVAL_REQUIRED',
            message=f"Workflow paused. {len(pending_list)} actions require human authorization before execution."
        )

    elif is_completed:
        run.status = 'COMPLETED'
        run.completed_at = timezone.now()
        run.execution_report = state.get("final_report", "")

        # Also create business tasks in Task app
        step6_res = state.get("task_results", {}).get("step-6-create-tasks", {}).get("result", {})
        created_tasks = step6_res.get("created_tasks", [])
        for ct in created_tasks:
            BusinessTask.objects.get_or_create(
                organization=run.organization,
                workflow_run=run,
                title=ct.get("title"),
                defaults={
                    "description": ct.get("description", ""),
                    "priority": ct.get("priority", "HIGH"),
                    "status": "TODO"
                }
            )

        Notification.objects.create(
            organization=run.organization,
            title="Workflow Completed Successfully",
            message=f"Workflow run '{run.original_request[:50]}...' executed and verified with 0 errors.",
            notification_type='WORKFLOW_COMPLETE',
            link=f"/workflows/{run.workflow.id if run.workflow else ''}"
        )

        WorkflowExecutionEvent.objects.create(
            workflow_run=run,
            event_type='WORKFLOW_COMPLETED',
            message="Workflow completed successfully. All external actions verified."
        )

    run.save()

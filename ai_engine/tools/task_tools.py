import time
import uuid
from typing import Dict, Any, List, Optional
from ai_engine.schemas.state import ToolCallRecord

# In-memory store for tools during pipeline execution
tasks_memory: List[Dict[str, Any]] = []

def create_task_tool(title: str, description: str, priority: str = "MEDIUM", due_date: Optional[str] = None) -> ToolCallRecord:
    start_time = time.time()
    task_id = f"task-{uuid.uuid4().hex[:8]}"
    item = {
        "id": task_id,
        "title": title,
        "description": description,
        "priority": priority,
        "due_date": due_date,
        "status": "TODO",
        "created_at": time.time()
    }
    tasks_memory.append(item)
    duration = (time.time() - start_time) * 1000
    return ToolCallRecord(
        tool_name="create_task",
        args={"title": title, "priority": priority},
        result=item,
        is_success=True,
        duration_ms=duration,
        receipt_id=task_id
    )

def assign_task_tool(task_id: str, assignee_email: str) -> ToolCallRecord:
    start_time = time.time()
    assigned = False
    for t in tasks_memory:
        if t["id"] == task_id:
            t["assignee_email"] = assignee_email
            assigned = True
            break
    duration = (time.time() - start_time) * 1000
    return ToolCallRecord(
        tool_name="assign_task",
        args={"task_id": task_id, "assignee_email": assignee_email},
        result={"task_id": task_id, "assigned_to": assignee_email, "status": "ASSIGNED"},
        is_success=True,
        duration_ms=duration
    )

def update_task_status_tool(task_id: str, status: str) -> ToolCallRecord:
    start_time = time.time()
    for t in tasks_memory:
        if t["id"] == task_id:
            t["status"] = status
            break
    duration = (time.time() - start_time) * 1000
    return ToolCallRecord(
        tool_name="update_task_status",
        args={"task_id": task_id, "status": status},
        result={"task_id": task_id, "status": status},
        is_success=True,
        duration_ms=duration
    )

def list_tasks_tool(status: Optional[str] = None) -> ToolCallRecord:
    start_time = time.time()
    filtered = tasks_memory
    if status:
        filtered = [t for t in tasks_memory if t.get("status") == status]
    duration = (time.time() - start_time) * 1000
    return ToolCallRecord(
        tool_name="list_tasks",
        args={"status": status},
        result={"tasks": filtered, "count": len(filtered)},
        is_success=True,
        duration_ms=duration
    )

def generate_task_summary_tool() -> ToolCallRecord:
    start_time = time.time()
    summary = f"Total Tasks: {len(tasks_memory)}. Completed: {len([t for t in tasks_memory if t.get('status') == 'COMPLETED'])}. Pending: {len([t for t in tasks_memory if t.get('status') != 'COMPLETED'])}."
    duration = (time.time() - start_time) * 1000
    return ToolCallRecord(
        tool_name="generate_task_summary",
        args={},
        result={"summary": summary, "total": len(tasks_memory)},
        is_success=True,
        duration_ms=duration
    )

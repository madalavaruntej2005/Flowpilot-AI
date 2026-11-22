from typing import List, Dict, Any, Optional
from pydantic import BaseModel, Field
import time

class ToolCallRecord(BaseModel):
    tool_name: str
    args: Dict[str, Any] = Field(default_factory=dict)
    result: Any = None
    is_success: bool = True
    duration_ms: float = 0.0
    idempotency_key: Optional[str] = None
    receipt_id: Optional[str] = None


class AgentResult(BaseModel):
    workflow_id: str
    agent_name: str
    task_id: str
    status: str = "SUCCESS"  # SUCCESS, FAILED, WAITING_APPROVAL
    result: Dict[str, Any] = Field(default_factory=dict)
    errors: List[str] = Field(default_factory=list)
    execution_time: float = 0.0
    tool_calls: List[ToolCallRecord] = Field(default_factory=list)
    approval_required: bool = False
    proposed_action: Optional[Dict[str, Any]] = None


class TaskItem(BaseModel):
    task_id: str
    agent_name: str
    title: str
    description: str
    dependencies: List[str] = Field(default_factory=list)
    status: str = "PENDING"  # PENDING, IN_PROGRESS, COMPLETED, FAILED, WAITING_APPROVAL
    requires_approval: bool = False
    output: Optional[Dict[str, Any]] = None


class PendingApproval(BaseModel):
    approval_id: str
    agent_name: str
    action_type: str  # SEND_EMAIL, SCHEDULE_MEETING, UPDATE_CRM, SLACK_BROADCAST
    risk_level: str = "MEDIUM"  # LOW, MEDIUM, HIGH, CRITICAL
    customer_info: Dict[str, Any] = Field(default_factory=dict)
    payload: Dict[str, Any] = Field(default_factory=dict)
    proposed_changes: Dict[str, Any] = Field(default_factory=dict)
    status: str = "PENDING"  # PENDING, APPROVED, REJECTED, EDITED_AND_APPROVED
    decision_reason: Optional[str] = None


class WorkflowState(BaseModel):
    workflow_id: str
    organization_id: str
    user_id: Optional[str] = None
    original_request: str
    execution_plan: List[TaskItem] = Field(default_factory=list)
    current_step: int = 0
    task_results: Dict[str, AgentResult] = Field(default_factory=dict)
    pending_approvals: List[PendingApproval] = Field(default_factory=list)
    approved_actions: List[Dict[str, Any]] = Field(default_factory=list)
    execution_errors: List[str] = Field(default_factory=list)
    final_report: str = ""
    is_paused: bool = False
    is_completed: bool = False
    iteration_count: int = 0

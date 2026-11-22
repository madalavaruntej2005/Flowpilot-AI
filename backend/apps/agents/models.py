import uuid
from django.db import models
from apps.organizations.models import Organization

class Agent(models.Model):
    SUPERVISOR = 'SUPERVISOR'
    EMAIL = 'EMAIL'
    CRM = 'CRM'
    CALENDAR = 'CALENDAR'
    TASK = 'TASK'
    VERIFICATION = 'VERIFICATION'

    AGENT_TYPE_CHOICES = (
        (SUPERVISOR, 'Supervisor Agent'),
        (EMAIL, 'Email Agent'),
        (CRM, 'CRM Agent'),
        (CALENDAR, 'Calendar Agent'),
        (TASK, 'Task Agent'),
        (VERIFICATION, 'Verification Agent'),
    )

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    organization = models.ForeignKey(Organization, on_delete=models.CASCADE, related_name='agents', null=True, blank=True)
    name = models.CharField(max_length=100)
    agent_type = models.CharField(max_length=50, choices=AGENT_TYPE_CHOICES, db_index=True)
    description = models.TextField()
    system_prompt = models.TextField()
    model_name = models.CharField(max_length=100, default='gpt-4o')
    temperature = models.FloatField(default=0.1)
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['name']

    def __str__(self):
        return f"{self.name} ({self.get_agent_type_display()})"


class AgentTool(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    agent = models.ForeignKey(Agent, on_delete=models.CASCADE, related_name='tools')
    name = models.CharField(max_length=100)
    tool_type = models.CharField(max_length=100)
    description = models.TextField()
    requires_approval = models.BooleanField(default=False)
    config = models.JSONField(default=dict, blank=True)

    def __str__(self):
        return f"{self.agent.name}: {self.name} (Approval: {self.requires_approval})"


class AgentExecution(models.Model):
    STATUS_CHOICES = (
        ('RUNNING', 'Running'),
        ('SUCCESS', 'Success'),
        ('FAILED', 'Failed'),
    )

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    agent = models.ForeignKey(Agent, on_delete=models.CASCADE, related_name='executions')
    workflow_run_id = models.UUIDField(db_index=True, null=True, blank=True)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='RUNNING')
    input_payload = models.JSONField(default=dict, blank=True)
    output_payload = models.JSONField(default=dict, blank=True)
    prompt_tokens = models.IntegerField(default=0)
    completion_tokens = models.IntegerField(default=0)
    total_cost = models.DecimalField(max_digits=10, decimal_places=6, default=0.0)
    execution_time_ms = models.FloatField(default=0.0)
    created_at = models.DateTimeField(auto_now_add=True, db_index=True)

    class Meta:
        ordering = ['-created_at']

import uuid
from django.db import models
from django.conf import settings

class AuditLog(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    organization_id = models.UUIDField(db_index=True, null=True, blank=True)
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True, blank=True)
    action = models.CharField(max_length=255, db_index=True)
    resource_type = models.CharField(max_length=100, db_index=True)
    resource_id = models.CharField(max_length=255, null=True, blank=True)
    details = models.JSONField(default=dict, blank=True)
    ip_address = models.GenericIPAddressField(null=True, blank=True)
    timestamp = models.DateTimeField(auto_now_add=True, db_index=True)

    class Meta:
        ordering = ['-timestamp']

    def __str__(self):
        return f"{self.action} on {self.resource_type} ({self.timestamp})"


class ToolExecution(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    organization_id = models.UUIDField(db_index=True, null=True, blank=True)
    workflow_run_id = models.UUIDField(db_index=True, null=True, blank=True)
    agent_name = models.CharField(max_length=100, db_index=True)
    tool_name = models.CharField(max_length=100, db_index=True)
    input_args = models.JSONField(default=dict, blank=True)
    output_result = models.JSONField(default=dict, blank=True)
    is_success = models.BooleanField(default=True)
    duration_ms = models.FloatField(default=0.0)
    idempotency_key = models.CharField(max_length=255, db_index=True, null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True, db_index=True)

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return f"{self.agent_name} -> {self.tool_name} ({'SUCCESS' if self.is_success else 'FAILED'})"


class ApplicationError(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    organization_id = models.UUIDField(db_index=True, null=True, blank=True)
    workflow_run_id = models.UUIDField(db_index=True, null=True, blank=True)
    error_type = models.CharField(max_length=255)
    message = models.TextField()
    traceback = models.TextField(blank=True)
    resolved = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True, db_index=True)

    class Meta:
        ordering = ['-created_at']


class UsageRecord(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    organization_id = models.UUIDField(db_index=True, null=True, blank=True)
    workflow_run_id = models.UUIDField(db_index=True, null=True, blank=True)
    agent_name = models.CharField(max_length=100, db_index=True)
    model_name = models.CharField(max_length=100)
    prompt_tokens = models.IntegerField(default=0)
    completion_tokens = models.IntegerField(default=0)
    total_tokens = models.IntegerField(default=0)
    estimated_cost = models.DecimalField(max_digits=10, decimal_places=6, default=0.0)
    created_at = models.DateTimeField(auto_now_add=True, db_index=True)

    class Meta:
        ordering = ['-created_at']

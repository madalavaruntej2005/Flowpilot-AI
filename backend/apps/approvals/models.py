import uuid
from django.db import models
from django.conf import settings
from apps.organizations.models import Organization
from apps.workflows.models import WorkflowRun

class Approval(models.Model):
    STATUS_CHOICES = (
        ('PENDING', 'Pending Review'),
        ('APPROVED', 'Approved'),
        ('REJECTED', 'Rejected'),
        ('EDITED_AND_APPROVED', 'Edited and Approved'),
    )

    RISK_LEVELS = (
        ('LOW', 'Low'),
        ('MEDIUM', 'Medium'),
        ('HIGH', 'High'),
        ('CRITICAL', 'Critical'),
    )

    ACTION_TYPES = (
        ('SEND_EMAIL', 'Send External Email'),
        ('SCHEDULE_MEETING', 'Create Calendar Meeting'),
        ('UPDATE_CRM', 'Update Customer CRM Record'),
        ('SLACK_BROADCAST', 'Slack External Notification'),
        ('DELETE_RECORD', 'Delete Record'),
    )

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    organization = models.ForeignKey(Organization, on_delete=models.CASCADE, related_name='approvals')
    workflow_run = models.ForeignKey(WorkflowRun, on_delete=models.CASCADE, related_name='approvals')
    agent_name = models.CharField(max_length=100)
    action_type = models.CharField(max_length=100, choices=ACTION_TYPES)
    risk_level = models.CharField(max_length=20, choices=RISK_LEVELS, default='MEDIUM')
    status = models.CharField(max_length=50, choices=STATUS_CHOICES, default='PENDING', db_index=True)
    customer_info = models.JSONField(default=dict, blank=True)
    payload = models.JSONField(default=dict, blank=True)
    proposed_changes = models.JSONField(default=dict, blank=True)
    rejection_reason = models.TextField(blank=True)
    approved_by = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True, blank=True)
    approved_at = models.DateTimeField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True, db_index=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return f"Approval {self.id} [{self.action_type} - {self.status}]"


class ApprovalAction(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    approval = models.ForeignKey(Approval, on_delete=models.CASCADE, related_name='actions')
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE)
    action_type = models.CharField(max_length=50) # 'APPROVE', 'REJECT', 'EDIT_AND_APPROVE'
    comments = models.TextField(blank=True)
    modified_payload = models.JSONField(default=dict, blank=True)
    timestamp = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-timestamp']


class ApprovalComment(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    approval = models.ForeignKey(Approval, on_delete=models.CASCADE, related_name='comments')
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE)
    comment = models.TextField()
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['created_at']

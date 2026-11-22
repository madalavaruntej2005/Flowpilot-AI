import uuid
from django.db import models
from apps.organizations.models import Organization

class Integration(models.Model):
    GMAIL = 'GMAIL'
    GOOGLE_CALENDAR = 'GOOGLE_CALENDAR'
    HUBSPOT = 'HUBSPOT'
    SLACK = 'SLACK'

    PROVIDER_CHOICES = (
        (GMAIL, 'Gmail'),
        (GOOGLE_CALENDAR, 'Google Calendar'),
        (HUBSPOT, 'HubSpot CRM'),
        (SLACK, 'Slack'),
    )

    HEALTH_STATUS_CHOICES = (
        ('HEALTHY', 'Healthy'),
        ('DEGRADED', 'Degraded'),
        ('DISCONNECTED', 'Disconnected'),
    )

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    organization = models.ForeignKey(Organization, on_delete=models.CASCADE, related_name='integrations')
    provider = models.CharField(max_length=50, choices=PROVIDER_CHOICES, db_index=True)
    account_email = models.CharField(max_length=255, blank=True)
    is_connected = models.BooleanField(default=False, db_index=True)
    health_status = models.CharField(max_length=50, choices=HEALTH_STATUS_CHOICES, default='DISCONNECTED')
    config = models.JSONField(default=dict, blank=True)
    last_synced_at = models.DateTimeField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        unique_together = ('organization', 'provider')
        ordering = ['provider']

    def __str__(self):
        return f"{self.organization.name} - {self.get_provider_display()} ({'Connected' if self.is_connected else 'Disconnected'})"


class IntegrationCredential(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    integration = models.OneToOneField(Integration, on_delete=models.CASCADE, related_name='credential')
    encrypted_access_token = models.TextField(blank=True)
    encrypted_refresh_token = models.TextField(blank=True)
    token_expiry = models.DateTimeField(null=True, blank=True)
    scopes = models.JSONField(default=list, blank=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f"Credentials for {self.integration}"


class IntegrationSyncLog(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    integration = models.ForeignKey(Integration, on_delete=models.CASCADE, related_name='sync_logs')
    sync_type = models.CharField(max_length=100)
    status = models.CharField(max_length=50) # 'SUCCESS', 'FAILED'
    items_synced = models.IntegerField(default=0)
    error_message = models.TextField(blank=True)
    timestamp = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-timestamp']

from rest_framework import viewsets, permissions
from .models import AuditLog, ToolExecution, ApplicationError, UsageRecord
from .serializers import (
    AuditLogSerializer, 
    ToolExecutionSerializer, 
    ApplicationErrorSerializer, 
    UsageRecordSerializer
)

class AuditLogViewSet(viewsets.ReadOnlyModelViewSet):
    serializer_class = AuditLogSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        org_id = self.request.query_params.get('organization_id')
        qs = AuditLog.objects.all()
        if org_id:
            qs = qs.filter(organization_id=org_id)
        return qs


class ToolExecutionViewSet(viewsets.ReadOnlyModelViewSet):
    serializer_class = ToolExecutionSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        run_id = self.request.query_params.get('workflow_run_id')
        qs = ToolExecution.objects.all()
        if run_id:
            qs = qs.filter(workflow_run_id=run_id)
        return qs


class ApplicationErrorViewSet(viewsets.ReadOnlyModelViewSet):
    serializer_class = ApplicationErrorSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        org_id = self.request.query_params.get('organization_id')
        qs = ApplicationError.objects.all()
        if org_id:
            qs = qs.filter(organization_id=org_id)
        return qs


class UsageRecordViewSet(viewsets.ReadOnlyModelViewSet):
    serializer_class = UsageRecordSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        org_id = self.request.query_params.get('organization_id')
        qs = UsageRecord.objects.all()
        if org_id:
            qs = qs.filter(organization_id=org_id)
        return qs

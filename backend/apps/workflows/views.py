import uuid
from django.utils import timezone
from rest_framework import viewsets, permissions, status
from rest_framework.decorators import action
from rest_framework.response import Response
from .models import Workflow, WorkflowRun, WorkflowExecutionEvent
from .serializers import WorkflowSerializer, WorkflowRunSerializer
from apps.audit.models import AuditLog

class WorkflowViewSet(viewsets.ModelViewSet):
    serializer_class = WorkflowSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        user = self.request.user
        org_id = self.request.query_params.get('organization_id')
        qs = Workflow.objects.all()
        if org_id:
            qs = qs.filter(organization_id=org_id)
        elif not user.is_superuser:
            qs = qs.filter(organization__memberships__user=user)
        return qs.distinct()

    @action(detail=True, methods=['post'])
    def run(self, request, pk=None):
        workflow = self.get_object()
        instruction = request.data.get('instruction') or request.data.get('request') or workflow.name

        # Create a new WorkflowRun
        thread_id = f"flow-{uuid.uuid4().hex[:12]}"
        run = WorkflowRun.objects.create(
            workflow=workflow,
            organization=workflow.organization,
            triggered_by=request.user,
            status='RUNNING',
            original_request=instruction,
            thread_id=thread_id,
            started_at=timezone.now(),
        )

        WorkflowExecutionEvent.objects.create(
            workflow_run=run,
            event_type='WORKFLOW_STARTED',
            message=f"Workflow run triggered: {instruction[:100]}...",
            metadata={'thread_id': thread_id}
        )

        AuditLog.objects.create(
            organization_id=workflow.organization.id,
            user=request.user,
            action='TRIGGER_WORKFLOW',
            resource_type='WorkflowRun',
            resource_id=str(run.id),
            details={'workflow_id': str(workflow.id), 'thread_id': thread_id}
        )

        # Trigger execution via runner service
        from apps.workflows.runner import execute_workflow_run
        execute_workflow_run(run)
        run.refresh_from_db()

        return Response(WorkflowRunSerializer(run).data, status=status.HTTP_201_CREATED)


class WorkflowRunViewSet(viewsets.ReadOnlyModelViewSet):
    serializer_class = WorkflowRunSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        user = self.request.user
        org_id = self.request.query_params.get('organization_id')
        qs = WorkflowRun.objects.prefetch_related('tasks', 'events', 'approvals').all()
        if org_id:
            qs = qs.filter(organization_id=org_id)
        elif not user.is_superuser:
            qs = qs.filter(organization__memberships__user=user)
        return qs.distinct()

    @action(detail=True, methods=['post'])
    def cancel(self, request, pk=None):
        run = self.get_object()
        if run.status in ['COMPLETED', 'FAILED', 'CANCELLED']:
            return Response({'error': f"Cannot cancel run in {run.status} state."}, status=status.HTTP_400_BAD_REQUEST)
        run.status = 'CANCELLED'
        run.completed_at = timezone.now()
        run.save(update_fields=['status', 'completed_at'])

        WorkflowExecutionEvent.objects.create(
            workflow_run=run,
            event_type='WORKFLOW_CANCELLED',
            message="Workflow cancelled by user request.",
        )
        return Response({'success': True, 'status': 'CANCELLED'})

    @action(detail=True, methods=['post'])
    def resume(self, request, pk=None):
        run = self.get_object()
        if run.status != 'PAUSED_FOR_APPROVAL':
            return Response({'error': f"Run is not in PAUSED_FOR_APPROVAL status (currently {run.status})."}, status=status.HTTP_400_BAD_REQUEST)
        
        from apps.workflows.runner import resume_workflow_run
        resume_workflow_run(run)
        run.refresh_from_db()
        return Response(WorkflowRunSerializer(run).data)

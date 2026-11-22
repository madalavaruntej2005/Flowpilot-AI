from rest_framework import viewsets, permissions, status
from rest_framework.decorators import action
from rest_framework.response import Response
from django.utils import timezone
from .models import Approval, ApprovalAction
from .serializers import ApprovalSerializer
from apps.workflows.models import WorkflowExecutionEvent
from apps.audit.models import AuditLog

class ApprovalViewSet(viewsets.ModelViewSet):
    serializer_class = ApprovalSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        user = self.request.user
        org_id = self.request.query_params.get('organization_id')
        status_filter = self.request.query_params.get('status')
        qs = Approval.objects.select_related('workflow_run', 'approved_by').prefetch_related('actions', 'comments').all()
        if org_id:
            qs = qs.filter(organization_id=org_id)
        elif not user.is_superuser:
            qs = qs.filter(organization__memberships__user=user)
        if status_filter:
            qs = qs.filter(status=status_filter.upper())
        return qs.distinct()

    @action(detail=True, methods=['post'])
    def approve(self, request, pk=None):
        approval = self.get_object()
        if approval.status != 'PENDING':
            return Response({'error': f"Approval is already in {approval.status} status."}, status=status.HTTP_400_BAD_REQUEST)

        approval.status = 'APPROVED'
        approval.approved_by = request.user
        approval.approved_at = timezone.now()
        approval.save()

        comments = request.data.get('comments', 'Approved by manager')
        ApprovalAction.objects.create(
            approval=approval,
            user=request.user,
            action_type='APPROVE',
            comments=comments,
            modified_payload=approval.payload,
        )

        AuditLog.objects.create(
            organization_id=approval.organization.id,
            user=request.user,
            action='APPROVE_ACTION',
            resource_type='Approval',
            resource_id=str(approval.id),
            details={'action_type': approval.action_type, 'agent_name': approval.agent_name}
        )

        WorkflowExecutionEvent.objects.create(
            workflow_run=approval.workflow_run,
            event_type='APPROVAL_GRANTED',
            message=f"Action {approval.action_type} approved by {request.user.email}."
        )

        # Check if all approvals for this run are complete, then resume workflow
        pending_count = approval.workflow_run.approvals.filter(status='PENDING').count()
        if pending_count == 0:
            from apps.workflows.runner import resume_workflow_run
            resume_workflow_run(approval.workflow_run)

        return Response(ApprovalSerializer(approval).data)

    @action(detail=True, methods=['post'])
    def reject(self, request, pk=None):
        approval = self.get_object()
        if approval.status != 'PENDING':
            return Response({'error': f"Approval is already in {approval.status} status."}, status=status.HTTP_400_BAD_REQUEST)

        reason = request.data.get('reason', 'Rejected by manager')
        approval.status = 'REJECTED'
        approval.rejection_reason = reason
        approval.approved_by = request.user
        approval.approved_at = timezone.now()
        approval.save()

        ApprovalAction.objects.create(
            approval=approval,
            user=request.user,
            action_type='REJECT',
            comments=reason,
        )

        WorkflowExecutionEvent.objects.create(
            workflow_run=approval.workflow_run,
            event_type='APPROVAL_REJECTED',
            message=f"Action {approval.action_type} rejected by {request.user.email}: {reason}"
        )

        # Mark workflow as terminated or notify supervisor
        approval.workflow_run.status = 'FAILED'
        approval.workflow_run.completed_at = timezone.now()
        approval.workflow_run.execution_report += f"\nWorkflow halted: Action {approval.action_type} was rejected by human reviewer ({reason})."
        approval.workflow_run.save(update_fields=['status', 'completed_at', 'execution_report'])

        return Response(ApprovalSerializer(approval).data)

    @action(detail=True, methods=['post'], url_path='edit-and-approve')
    def edit_and_approve(self, request, pk=None):
        approval = self.get_object()
        if approval.status != 'PENDING':
            return Response({'error': f"Approval is already in {approval.status} status."}, status=status.HTTP_400_BAD_REQUEST)

        edited_payload = request.data.get('payload', approval.payload)
        comments = request.data.get('comments', 'Edited and approved by manager')

        approval.status = 'EDITED_AND_APPROVED'
        approval.payload = edited_payload
        approval.approved_by = request.user
        approval.approved_at = timezone.now()
        approval.save()

        ApprovalAction.objects.create(
            approval=approval,
            user=request.user,
            action_type='EDIT_AND_APPROVE',
            comments=comments,
            modified_payload=edited_payload,
        )

        WorkflowExecutionEvent.objects.create(
            workflow_run=approval.workflow_run,
            event_type='APPROVAL_EDITED_AND_GRANTED',
            message=f"Action {approval.action_type} edited and approved by {request.user.email}."
        )

        pending_count = approval.workflow_run.approvals.filter(status='PENDING').count()
        if pending_count == 0:
            from apps.workflows.runner import resume_workflow_run
            resume_workflow_run(approval.workflow_run)

        return Response(ApprovalSerializer(approval).data)

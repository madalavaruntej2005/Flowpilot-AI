from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import permissions
from django.db.models import Count, Sum, Avg
from django.utils import timezone
from datetime import timedelta

from apps.workflows.models import WorkflowRun, Workflow
from apps.agents.models import Agent, AgentExecution
from apps.approvals.models import Approval
from apps.tasks.models import BusinessTask
from apps.audit.models import UsageRecord
from apps.integrations.models import Integration

class AnalyticsOverviewView(APIView):
    permission_classes = [permissions.IsAuthenticated]

    def get(self, request):
        org_id = request.query_params.get('organization_id')
        runs_qs = WorkflowRun.objects.all()
        tasks_qs = BusinessTask.objects.all()
        approvals_qs = Approval.objects.all()
        agents_qs = Agent.objects.all()
        integrations_qs = Integration.objects.all()
        usage_qs = UsageRecord.objects.all()

        if org_id:
            runs_qs = runs_qs.filter(organization_id=org_id)
            tasks_qs = tasks_qs.filter(organization_id=org_id)
            approvals_qs = approvals_qs.filter(organization_id=org_id)
            agents_qs = agents_qs.filter(organization_id=org_id)
            integrations_qs = integrations_qs.filter(organization_id=org_id)
            usage_qs = usage_qs.filter(organization_id=org_id)

        total_workflows = runs_qs.count()
        active_workflows = runs_qs.filter(status__in=['RUNNING', 'PAUSED_FOR_APPROVAL']).count()
        completed_workflows = runs_qs.filter(status='COMPLETED').count()
        failed_workflows = runs_qs.filter(status='FAILED').count()

        pending_approvals = approvals_qs.filter(status='PENDING').count()
        completed_tasks = tasks_qs.filter(status='COMPLETED').count()
        total_tasks = tasks_qs.count()

        # Token & cost aggregations
        usage_totals = usage_qs.aggregate(
            total_prompt=Sum('prompt_tokens'),
            total_completion=Sum('completion_tokens'),
            total_tokens=Sum('total_tokens'),
            total_cost=Sum('estimated_cost')
        )

        # Estimated human hours saved: each completed workflow saves ~1.5 hours of manual work
        estimated_hours_saved = round(completed_workflows * 1.5 + completed_tasks * 0.5, 1)

        # Recent executions
        recent_runs = runs_qs.order_by('-created_at')[:5].values(
            'id', 'original_request', 'status', 'created_at', 'completed_at'
        )

        return Response({
            'total_workflows': total_workflows,
            'active_workflows': active_workflows,
            'completed_workflows': completed_workflows,
            'failed_workflows': failed_workflows,
            'success_rate': round((completed_workflows / total_workflows * 100), 1) if total_workflows > 0 else 100.0,
            'pending_approvals': pending_approvals,
            'completed_tasks': completed_tasks,
            'total_tasks': total_tasks,
            'total_agents': agents_qs.count(),
            'connected_integrations': integrations_qs.filter(is_connected=True).count(),
            'total_tokens': usage_totals['total_tokens'] or 0,
            'total_cost': float(usage_totals['total_cost'] or 0.0),
            'estimated_hours_saved': estimated_hours_saved,
            'recent_executions': list(recent_runs),
        })


class AnalyticsWorkflowsView(APIView):
    permission_classes = [permissions.IsAuthenticated]

    def get(self, request):
        org_id = request.query_params.get('organization_id')
        runs_qs = WorkflowRun.objects.all()
        if org_id:
            runs_qs = runs_qs.filter(organization_id=org_id)

        # Group runs by day for the last 7 days
        today = timezone.now().date()
        days_data = []
        for i in range(6, -1, -1):
            date_target = today - timedelta(days=i)
            day_runs = runs_qs.filter(created_at__date=date_target)
            days_data.append({
                'date': date_target.strftime('%b %d'),
                'total': day_runs.count(),
                'completed': day_runs.filter(status='COMPLETED').count(),
                'failed': day_runs.filter(status='FAILED').count(),
            })

        status_breakdown = list(runs_qs.values('status').annotate(count=Count('id')))

        return Response({
            'daily_trends': days_data,
            'status_breakdown': status_breakdown,
        })


class AnalyticsAgentsView(APIView):
    permission_classes = [permissions.IsAuthenticated]

    def get(self, request):
        org_id = request.query_params.get('organization_id')
        agents = Agent.objects.all()
        if org_id:
            agents = agents.filter(organization_id=org_id)

        result = []
        for agent in agents:
            executions = agent.executions.all()
            total_execs = executions.count()
            successful = executions.filter(status='SUCCESS').count()
            avg_duration = executions.aggregate(avg=Avg('execution_time_ms'))['avg'] or 0.0

            result.append({
                'agent_id': agent.id,
                'name': agent.name,
                'type': agent.agent_type,
                'is_active': agent.is_active,
                'executions_count': total_execs,
                'success_rate': round(successful / total_execs * 100, 1) if total_execs > 0 else 100.0,
                'average_duration_ms': round(avg_duration, 1),
            })

        return Response(result)


class AnalyticsUsageView(APIView):
    permission_classes = [permissions.IsAuthenticated]

    def get(self, request):
        org_id = request.query_params.get('organization_id')
        usage_qs = UsageRecord.objects.all()
        if org_id:
            usage_qs = usage_qs.filter(organization_id=org_id)

        by_agent = list(usage_qs.values('agent_name').annotate(
            tokens=Sum('total_tokens'),
            cost=Sum('estimated_cost')
        ).order_by('-tokens'))

        return Response({
            'by_agent': by_agent,
            'total_tokens': usage_qs.aggregate(t=Sum('total_tokens'))['t'] or 0,
            'total_cost': float(usage_qs.aggregate(c=Sum('estimated_cost'))['c'] or 0.0),
        })

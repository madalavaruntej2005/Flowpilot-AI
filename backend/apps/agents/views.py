from rest_framework import viewsets, permissions, status
from rest_framework.decorators import action
from rest_framework.response import Response
from .models import Agent, AgentExecution
from .serializers import AgentSerializer, AgentExecutionSerializer

class AgentViewSet(viewsets.ModelViewSet):
    serializer_class = AgentSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        user = self.request.user
        org_id = self.request.query_params.get('organization_id')
        qs = Agent.objects.all()
        if org_id:
            qs = qs.filter(organization_id=org_id)
        elif not user.is_superuser:
            qs = qs.filter(organization__memberships__user=user)
        return qs.distinct()

    @action(detail=True, methods=['post'])
    def enable(self, request, pk=None):
        agent = self.get_object()
        agent.is_active = True
        agent.save(update_fields=['is_active'])
        return Response({'success': True, 'is_active': True})

    @action(detail=True, methods=['post'])
    def disable(self, request, pk=None):
        agent = self.get_object()
        agent.is_active = False
        agent.save(update_fields=['is_active'])
        return Response({'success': True, 'is_active': False})

    @action(detail=True, methods=['get'])
    def executions(self, request, pk=None):
        agent = self.get_object()
        executions = agent.executions.all()[:50]
        serializer = AgentExecutionSerializer(executions, many=True)
        return Response(serializer.data)

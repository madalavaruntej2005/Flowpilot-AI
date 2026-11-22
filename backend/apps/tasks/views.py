from rest_framework import viewsets, permissions
from .models import BusinessTask
from .serializers import BusinessTaskSerializer

class BusinessTaskViewSet(viewsets.ModelViewSet):
    serializer_class = BusinessTaskSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        user = self.request.user
        org_id = self.request.query_params.get('organization_id')
        qs = BusinessTask.objects.prefetch_related('assignments__assigned_to').all()
        if org_id:
            qs = qs.filter(organization_id=org_id)
        elif not user.is_superuser:
            qs = qs.filter(organization__memberships__user=user)
        return qs.distinct()

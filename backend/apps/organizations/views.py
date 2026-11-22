from rest_framework import viewsets, permissions, status
from rest_framework.decorators import action
from rest_framework.response import Response
from django.shortcuts import get_object_or_404
from .models import Organization, OrganizationMembership
from .serializers import OrganizationSerializer, OrganizationMembershipSerializer
from apps.accounts.models import Role

class OrganizationViewSet(viewsets.ModelViewSet):
    serializer_class = OrganizationSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        user = self.request.user
        if user.is_superuser:
            return Organization.objects.all()
        return Organization.objects.filter(memberships__user=user)

    def perform_create(self, serializer):
        org = serializer.save()
        admin_role, _ = Role.objects.get_or_create(name=Role.ADMIN)
        OrganizationMembership.objects.create(
            organization=org,
            user=self.request.user,
            role=admin_role,
        )

    @action(detail=True, methods=['get'])
    def members(self, request, pk=None):
        org = self.get_object()
        memberships = org.memberships.select_related('user', 'role').all()
        serializer = OrganizationMembershipSerializer(memberships, many=True)
        return Response(serializer.data)

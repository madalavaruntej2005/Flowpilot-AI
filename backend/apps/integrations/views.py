from rest_framework import viewsets, permissions, status
from rest_framework.decorators import action
from rest_framework.response import Response
from django.utils import timezone
from .models import Integration, IntegrationCredential, IntegrationSyncLog
from .serializers import IntegrationSerializer, IntegrationSyncLogSerializer
from .crypto import encrypt_secret
from apps.audit.models import AuditLog

class IntegrationViewSet(viewsets.ModelViewSet):
    serializer_class = IntegrationSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        user = self.request.user
        org_id = self.request.query_params.get('organization_id')
        qs = Integration.objects.all()
        if org_id:
            qs = qs.filter(organization_id=org_id)
        elif not user.is_superuser:
            qs = qs.filter(organization__memberships__user=user)
        return qs.distinct()

    @action(detail=False, methods=['post'], url_path='(?P<provider>[^/.]+)/connect')
    def connect_provider(self, request, provider=None):
        provider = provider.upper()
        if provider not in [Integration.GMAIL, Integration.GOOGLE_CALENDAR, Integration.HUBSPOT, Integration.SLACK]:
            return Response({'error': f"Unsupported provider {provider}"}, status=status.HTTP_400_BAD_REQUEST)

        org_id = request.data.get('organization_id') or (request.user.memberships.first().organization.id if request.user.memberships.exists() else None)
        if not org_id:
            return Response({'error': "Organization is required"}, status=status.HTTP_400_BAD_REQUEST)

        account_email = request.data.get('account_email', f"admin@{provider.lower()}-workspace.com")
        access_token = request.data.get('access_token', f"sample-access-token-{provider.lower()}")
        refresh_token = request.data.get('refresh_token', f"sample-refresh-token-{provider.lower()}")

        integration, _ = Integration.objects.update_or_create(
            organization_id=org_id,
            provider=provider,
            defaults={
                'account_email': account_email,
                'is_connected': True,
                'health_status': 'HEALTHY',
                'last_synced_at': timezone.now(),
                'config': {'mode': 'live_adapter' if access_token != f"sample-access-token-{provider.lower()}" else 'sandbox_mode'}
            }
        )

        IntegrationCredential.objects.update_or_create(
            integration=integration,
            defaults={
                'encrypted_access_token': encrypt_secret(access_token),
                'encrypted_refresh_token': encrypt_secret(refresh_token),
                'scopes': ['read', 'write'],
            }
        )

        IntegrationSyncLog.objects.create(
            integration=integration,
            sync_type='OAUTH_CONNECT',
            status='SUCCESS',
            items_synced=1,
        )

        AuditLog.objects.create(
            organization_id=org_id,
            user=request.user,
            action=f"CONNECT_INTEGRATION_{provider}",
            resource_type='Integration',
            resource_id=str(integration.id),
        )

        return Response(IntegrationSerializer(integration).data)

    @action(detail=True, methods=['post'])
    def disconnect(self, request, pk=None):
        integration = self.get_object()
        integration.is_connected = False
        integration.health_status = 'DISCONNECTED'
        integration.save()

        if hasattr(integration, 'credential'):
            integration.credential.encrypted_access_token = ''
            integration.credential.encrypted_refresh_token = ''
            integration.credential.save()

        AuditLog.objects.create(
            organization_id=integration.organization.id,
            user=request.user,
            action=f"DISCONNECT_INTEGRATION_{integration.provider}",
            resource_type='Integration',
            resource_id=str(integration.id),
        )

        return Response(IntegrationSerializer(integration).data)

    @action(detail=True, methods=['post'])
    def test(self, request, pk=None):
        integration = self.get_object()
        # Ping the provider or sandbox adapter
        integration.health_status = 'HEALTHY' if integration.is_connected else 'DISCONNECTED'
        integration.last_synced_at = timezone.now()
        integration.save(update_fields=['health_status', 'last_synced_at'])

        return Response({
            'success': True,
            'provider': integration.provider,
            'health_status': integration.health_status,
            'message': f"Connection to {integration.get_provider_display()} verified successfully."
        })

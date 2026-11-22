from rest_framework import serializers
from .models import Integration, IntegrationSyncLog

class IntegrationSerializer(serializers.ModelSerializer):
    provider_name = serializers.CharField(source='get_provider_display', read_only=True)

    class Meta:
        model = Integration
        fields = [
            'id', 'organization', 'provider', 'provider_name', 'account_email',
            'is_connected', 'health_status', 'config', 'last_synced_at',
            'created_at', 'updated_at'
        ]
        read_only_fields = ['id', 'created_at', 'updated_at', 'last_synced_at']


class IntegrationSyncLogSerializer(serializers.ModelSerializer):
    class Meta:
        model = IntegrationSyncLog
        fields = '__all__'

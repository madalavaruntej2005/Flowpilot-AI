from rest_framework import serializers
from .models import AuditLog, ToolExecution, ApplicationError, UsageRecord

class AuditLogSerializer(serializers.ModelSerializer):
    user_email = serializers.EmailField(source='user.email', read_only=True)

    class Meta:
        model = AuditLog
        fields = ['id', 'organization_id', 'user', 'user_email', 'action', 'resource_type', 'resource_id', 'details', 'ip_address', 'timestamp']


class ToolExecutionSerializer(serializers.ModelSerializer):
    class Meta:
        model = ToolExecution
        fields = '__all__'


class ApplicationErrorSerializer(serializers.ModelSerializer):
    class Meta:
        model = ApplicationError
        fields = '__all__'


class UsageRecordSerializer(serializers.ModelSerializer):
    class Meta:
        model = UsageRecord
        fields = '__all__'

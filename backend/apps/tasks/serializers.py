from rest_framework import serializers
from .models import BusinessTask, TaskAssignment

class TaskAssignmentSerializer(serializers.ModelSerializer):
    user_email = serializers.EmailField(source='assigned_to.email', read_only=True)
    user_name = serializers.CharField(source='assigned_to.full_name', read_only=True)

    class Meta:
        model = TaskAssignment
        fields = ['id', 'assigned_to', 'user_email', 'user_name', 'assigned_by', 'assigned_at']


class BusinessTaskSerializer(serializers.ModelSerializer):
    assignments = TaskAssignmentSerializer(many=True, read_only=True)

    class Meta:
        model = BusinessTask
        fields = [
            'id', 'organization', 'workflow_run', 'title', 'description',
            'priority', 'status', 'due_date', 'assignments', 'created_at', 'updated_at'
        ]
        read_only_fields = ['id', 'created_at', 'updated_at']

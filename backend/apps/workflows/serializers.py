from rest_framework import serializers
from .models import Workflow, WorkflowNode, WorkflowRun, WorkflowTask, WorkflowExecutionEvent

class WorkflowNodeSerializer(serializers.ModelSerializer):
    class Meta:
        model = WorkflowNode
        fields = '__all__'


class WorkflowSerializer(serializers.ModelSerializer):
    nodes = WorkflowNodeSerializer(many=True, read_only=True)
    runs_count = serializers.IntegerField(source='runs.count', read_only=True)

    class Meta:
        model = Workflow
        fields = ['id', 'organization', 'name', 'description', 'trigger_type', 'graph_definition', 'is_active', 'nodes', 'runs_count', 'created_at', 'updated_at']
        read_only_fields = ['id', 'created_at', 'updated_at']


class WorkflowTaskSerializer(serializers.ModelSerializer):
    agent_name = serializers.CharField(source='agent.name', read_only=True)

    class Meta:
        model = WorkflowTask
        fields = '__all__'


class WorkflowExecutionEventSerializer(serializers.ModelSerializer):
    class Meta:
        model = WorkflowExecutionEvent
        fields = '__all__'


class WorkflowRunSerializer(serializers.ModelSerializer):
    tasks = WorkflowTaskSerializer(many=True, read_only=True)
    events = WorkflowExecutionEventSerializer(many=True, read_only=True)
    workflow_name = serializers.CharField(source='workflow.name', read_only=True)
    pending_approvals_count = serializers.SerializerMethodField()

    class Meta:
        model = WorkflowRun
        fields = [
            'id', 'workflow', 'workflow_name', 'organization', 'triggered_by', 
            'status', 'original_request', 'thread_id', 'checkpoint_id', 
            'execution_state', 'execution_report', 'pending_approvals_count',
            'started_at', 'completed_at', 'created_at', 'tasks', 'events'
        ]
        read_only_fields = ['id', 'thread_id', 'created_at', 'started_at', 'completed_at']

    def get_pending_approvals_count(self, obj):
        return obj.approvals.filter(status='PENDING').count()

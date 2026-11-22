from rest_framework import serializers
from .models import Agent, AgentTool, AgentExecution

class AgentToolSerializer(serializers.ModelSerializer):
    class Meta:
        model = AgentTool
        fields = ['id', 'name', 'tool_type', 'description', 'requires_approval', 'config']


class AgentExecutionSerializer(serializers.ModelSerializer):
    agent_name = serializers.CharField(source='agent.name', read_only=True)

    class Meta:
        model = AgentExecution
        fields = '__all__'


class AgentSerializer(serializers.ModelSerializer):
    tools = AgentToolSerializer(many=True, read_only=True)
    execution_count = serializers.IntegerField(source='executions.count', read_only=True)

    class Meta:
        model = Agent
        fields = [
            'id', 'organization', 'name', 'agent_type', 'description', 
            'system_prompt', 'model_name', 'temperature', 'is_active', 
            'tools', 'execution_count', 'created_at', 'updated_at'
        ]
        read_only_fields = ['id', 'created_at', 'updated_at']

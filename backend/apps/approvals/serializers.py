from rest_framework import serializers
from .models import Approval, ApprovalAction, ApprovalComment

class ApprovalActionSerializer(serializers.ModelSerializer):
    user_email = serializers.EmailField(source='user.email', read_only=True)

    class Meta:
        model = ApprovalAction
        fields = '__all__'


class ApprovalCommentSerializer(serializers.ModelSerializer):
    user_email = serializers.EmailField(source='user.email', read_only=True)

    class Meta:
        model = ApprovalComment
        fields = '__all__'


class ApprovalSerializer(serializers.ModelSerializer):
    actions = ApprovalActionSerializer(many=True, read_only=True)
    comments = ApprovalCommentSerializer(many=True, read_only=True)
    approved_by_email = serializers.EmailField(source='approved_by.email', read_only=True)
    workflow_request = serializers.CharField(source='workflow_run.original_request', read_only=True)

    class Meta:
        model = Approval
        fields = [
            'id', 'organization', 'workflow_run', 'workflow_request', 'agent_name',
            'action_type', 'risk_level', 'status', 'customer_info', 'payload',
            'proposed_changes', 'rejection_reason', 'approved_by', 'approved_by_email',
            'approved_at', 'created_at', 'updated_at', 'actions', 'comments'
        ]
        read_only_fields = ['id', 'created_at', 'updated_at', 'approved_at', 'approved_by']

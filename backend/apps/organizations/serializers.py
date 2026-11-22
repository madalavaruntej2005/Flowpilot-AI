from rest_framework import serializers
from .models import Organization, OrganizationMembership
from apps.accounts.models import Role

class OrganizationSerializer(serializers.ModelSerializer):
    member_count = serializers.IntegerField(source='memberships.count', read_only=True)

    class Meta:
        model = Organization
        fields = ['id', 'name', 'slug', 'domain', 'is_active', 'settings', 'member_count', 'created_at', 'updated_at']
        read_only_fields = ['id', 'created_at', 'updated_at']


class OrganizationMembershipSerializer(serializers.ModelSerializer):
    user_email = serializers.EmailField(source='user.email', read_only=True)
    user_name = serializers.CharField(source='user.full_name', read_only=True)
    role_name = serializers.CharField(source='role.name', read_only=True)

    class Meta:
        model = OrganizationMembership
        fields = ['id', 'organization', 'user', 'user_email', 'user_name', 'role', 'role_name', 'joined_at']
        read_only_fields = ['id', 'joined_at']

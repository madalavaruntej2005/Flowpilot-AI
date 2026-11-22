from rest_framework import serializers
from django.contrib.auth import authenticate
from .models import User, Role

class UserSerializer(serializers.ModelSerializer):
    organizations = serializers.SerializerMethodField()

    class Meta:
        model = User
        fields = ['id', 'email', 'full_name', 'is_active', 'is_staff', 'organizations', 'created_at']
        read_only_fields = ['id', 'created_at', 'organizations']

    def get_organizations(self, obj):
        memberships = obj.memberships.select_related('organization', 'role').all()
        return [
            {
                'organization_id': m.organization.id,
                'organization_name': m.organization.name,
                'organization_slug': m.organization.slug,
                'role': m.role.name if m.role else 'EMPLOYEE',
            }
            for m in memberships
        ]


class RegisterSerializer(serializers.Serializer):
    email = serializers.EmailField()
    password = serializers.CharField(write_only=True, min_length=8)
    full_name = serializers.CharField(max_length=255)
    organization_name = serializers.CharField(max_length=255, required=False, default='My Organization')

    def validate_email(self, value):
        if User.objects.filter(email=value.lower()).exists():
            raise serializers.ValidationError("A user with this email already exists.")
        return value.lower()


class LoginSerializer(serializers.Serializer):
    email = serializers.EmailField()
    password = serializers.CharField(write_only=True)

    def validate(self, attrs):
        email = attrs.get('email', '').lower()
        password = attrs.get('password', '')
        user = authenticate(email=email, password=password)
        if not user:
            raise serializers.ValidationError('Invalid email or password.')
        if not user.is_active:
            raise serializers.ValidationError('User account is disabled.')
        attrs['user'] = user
        return attrs

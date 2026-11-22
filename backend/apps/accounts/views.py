from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status, permissions
from rest_framework_simplejwt.tokens import RefreshToken
from django.db import transaction
from django.utils.text import slugify

from .models import User, Role
from .serializers import UserSerializer, RegisterSerializer, LoginSerializer
from apps.organizations.models import Organization, OrganizationMembership

class RegisterView(APIView):
    permission_classes = [permissions.AllowAny]

    def post(self, request):
        serializer = RegisterSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        data = serializer.validated_data

        with transaction.atomic():
            user = User.objects.create_user(
                email=data['email'],
                password=data['password'],
                full_name=data['full_name'],
            )

            # Create default Admin role if it doesn't exist
            admin_role, _ = Role.objects.get_or_create(
                name=Role.ADMIN,
                defaults={'description': 'Full administrative control'}
            )
            Role.objects.get_or_create(
                name=Role.MANAGER,
                defaults={'description': 'Workflow manager and approval authority'}
            )
            Role.objects.get_or_create(
                name=Role.EMPLOYEE,
                defaults={'description': 'Standard employee access'}
            )

            # Create default organization for new user
            org_name = data.get('organization_name') or f"{data['full_name']}'s Org"
            base_slug = slugify(org_name) or 'org'
            slug = base_slug
            counter = 1
            while Organization.objects.filter(slug=slug).exists():
                slug = f"{base_slug}-{counter}"
                counter += 1

            organization = Organization.objects.create(
                name=org_name,
                slug=slug,
            )

            OrganizationMembership.objects.create(
                organization=organization,
                user=user,
                role=admin_role,
            )

        refresh = RefreshToken.for_user(user)
        return Response({
            'success': True,
            'message': 'Registration successful.',
            'user': UserSerializer(user).data,
            'organization': {
                'id': organization.id,
                'name': organization.name,
                'slug': organization.slug,
            },
            'tokens': {
                'refresh': str(refresh),
                'access': str(refresh.access_token),
            }
        }, status=status.HTTP_201_CREATED)


class LoginView(APIView):
    permission_classes = [permissions.AllowAny]

    def post(self, request):
        serializer = LoginSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        user = serializer.validated_data['user']
        refresh = RefreshToken.for_user(user)
        return Response({
            'success': True,
            'user': UserSerializer(user).data,
            'tokens': {
                'refresh': str(refresh),
                'access': str(refresh.access_token),
            }
        })


class MeView(APIView):
    permission_classes = [permissions.IsAuthenticated]

    def get(self, request):
        return Response({
            'success': True,
            'user': UserSerializer(request.user).data
        })

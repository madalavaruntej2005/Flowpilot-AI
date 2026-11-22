import os
import sys
import uuid
from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parent.parent
BACKEND_DIR = ROOT_DIR / 'backend'
for p in (str(ROOT_DIR), str(BACKEND_DIR)):
    if p not in sys.path:
        sys.path.insert(0, p)

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'config.settings')
import django
django.setup()

from rest_framework.test import APITestCase
from apps.accounts.models import User, Role
from apps.organizations.models import Organization, OrganizationMembership

class AuthAndOrganizationsTestCase(APITestCase):
    def test_user_registration_and_login(self):
        suffix = uuid.uuid4().hex[:6]
        test_email = f"sarah.{suffix}@skyline.org"
        test_org_name = f"Skyline Logistics {suffix}"

        # Test Registration
        reg_payload = {
            "email": test_email,
            "password": "SecurePassword123!",
            "full_name": "Sarah Connor",
            "organization_name": test_org_name
        }
        response = self.client.post("/api/v1/auth/register/", reg_payload, format="json")
        self.assertEqual(response.status_code, 201, f"Register failed: {response.data}")
        self.assertIn("tokens", response.data)
        self.assertIn("access", response.data["tokens"])
        access_token = response.data["tokens"]["access"]

        # Assert User and Organization persisted in database
        registered_user = User.objects.get(email=test_email)
        self.assertEqual(registered_user.full_name, "Sarah Connor")
        registered_org = Organization.objects.get(name=test_org_name)
        membership = OrganizationMembership.objects.get(user=registered_user, organization=registered_org)
        self.assertEqual(membership.role.name, Role.ADMIN)

        # Test Login
        login_payload = {
            "email": test_email,
            "password": "SecurePassword123!"
        }
        login_resp = self.client.post("/api/v1/auth/login/", login_payload, format="json")
        self.assertEqual(login_resp.status_code, 200, f"Login failed: {login_resp.data}")
        self.assertIn("tokens", login_resp.data)

        # Test /auth/me/ with Bearer token
        self.client.credentials(HTTP_AUTHORIZATION=f"Bearer {access_token}")
        me_resp = self.client.get("/api/v1/auth/me/")
        self.assertEqual(me_resp.status_code, 200)
        self.assertEqual(me_resp.data["user"]["email"], test_email)

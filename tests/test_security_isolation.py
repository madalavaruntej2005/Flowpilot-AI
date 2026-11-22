import sys
from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parent.parent
BACKEND_DIR = ROOT_DIR / 'backend'
for p in (str(ROOT_DIR), str(BACKEND_DIR)):
    if p not in sys.path:
        sys.path.insert(0, p)

from rest_framework.test import APITestCase
from apps.accounts.models import User, Role
from apps.organizations.models import Organization, OrganizationMembership
from apps.workflows.models import Workflow

class SecurityIsolationTestCase(APITestCase):
    def test_cross_organization_data_isolation(self):
        role_admin, _ = Role.objects.get_or_create(name=Role.ADMIN, defaults={'description': 'Admin'})

        # Create Org A and Org B
        org_a, _ = Organization.objects.get_or_create(name="Alpha Corp", slug="alpha-corp")
        org_b, _ = Organization.objects.get_or_create(name="Beta Corp", slug="beta-corp")

        # User A belongs strictly to Org A
        user_a, _ = User.objects.get_or_create(email="user.a@alphacorp.com", defaults={"full_name": "User Alpha"})
        OrganizationMembership.objects.get_or_create(organization=org_a, user=user_a, defaults={"role": role_admin})

        # User B belongs strictly to Org B
        user_b, _ = User.objects.get_or_create(email="user.b@betacorp.com", defaults={"full_name": "User Beta"})
        OrganizationMembership.objects.get_or_create(organization=org_b, user=user_b, defaults={"role": role_admin})

        # Workflow in Org B
        wf_b, _ = Workflow.objects.get_or_create(
            organization=org_b,
            name="Confidential Beta Operations",
            defaults={"description": "Internal Beta Workflow"}
        )

        # User A requests workflows - must NOT see Org B's confidential workflow
        self.client.force_authenticate(user=user_a)
        resp = self.client.get("/api/v1/workflows/")
        self.assertEqual(resp.status_code, 200)
        returned_names = [wf["name"] for wf in resp.data["results"]]
        self.assertNotIn("Confidential Beta Operations", returned_names)

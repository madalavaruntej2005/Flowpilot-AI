import os
import sys
import uuid
from pathlib import Path
from typing import Any

ROOT_DIR = Path(__file__).resolve().parent.parent
BACKEND_DIR = ROOT_DIR / 'backend'
for p in (str(ROOT_DIR), str(BACKEND_DIR)):
    if p not in sys.path:
        sys.path.insert(0, p)

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'config.settings')
import django  # noqa: E402
django.setup()

from rest_framework.test import APITestCase  # noqa: E402

try:
    from apps.accounts.models import User, Role  # noqa: E402
    from apps.organizations.models import Organization, OrganizationMembership  # noqa: E402
    from apps.workflows.models import Workflow  # noqa: E402
except (ImportError, ModuleNotFoundError):
    from backend.apps.accounts.models import User, Role  # type: ignore # noqa: E402
    from backend.apps.organizations.models import Organization, OrganizationMembership  # type: ignore # noqa: E402
    from backend.apps.workflows.models import Workflow  # type: ignore # noqa: E402


class SecurityIsolationTestCase(APITestCase):
    client: Any

    def test_cross_organization_data_isolation(self) -> None:
        role_admin, _ = Role.objects.get_or_create(name=Role.ADMIN, defaults={'description': 'Admin'})

        # Create Org A and Org B
        unique_suffix = uuid.uuid4().hex[:6]
        org_a, _ = Organization.objects.get_or_create(
            name=f"Alpha Corp {unique_suffix}",
            slug=f"alpha-corp-{unique_suffix}"
        )
        org_b, _ = Organization.objects.get_or_create(
            name=f"Beta Corp {unique_suffix}",
            slug=f"beta-corp-{unique_suffix}"
        )

        # User A belongs strictly to Org A
        user_a, _ = User.objects.get_or_create(
            email=f"user.a.{unique_suffix}@alphacorp.com",
            defaults={"full_name": "User Alpha"}
        )
        OrganizationMembership.objects.get_or_create(organization=org_a, user=user_a, defaults={"role": role_admin})

        # User B belongs strictly to Org B
        user_b, _ = User.objects.get_or_create(
            email=f"user.b.{unique_suffix}@betacorp.com",
            defaults={"full_name": "User Beta"}
        )
        OrganizationMembership.objects.get_or_create(organization=org_b, user=user_b, defaults={"role": role_admin})

        # Workflow in Org B
        wf_b, _ = Workflow.objects.get_or_create(
            organization=org_b,
            name=f"Confidential Beta Operations {unique_suffix}",
            defaults={"description": "Internal Beta Workflow"}
        )

        # User A requests workflows - must NOT see Org B's confidential workflow
        self.client.force_authenticate(user=user_a)
        resp: Any = self.client.get("/api/v1/workflows/")
        self.assertEqual(resp.status_code, 200)
        returned_names = [wf["name"] for wf in resp.data["results"]]
        self.assertNotIn(f"Confidential Beta Operations {unique_suffix}", returned_names)

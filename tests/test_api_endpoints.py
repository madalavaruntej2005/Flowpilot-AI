import os
import sys
from pathlib import Path
from typing import Any

# Ensure workspace root and backend directory are in sys.path
ROOT_DIR = Path(__file__).resolve().parent.parent
BACKEND_DIR = ROOT_DIR / 'backend'
for p in (str(ROOT_DIR), str(BACKEND_DIR)):
    if p not in sys.path:
        sys.path.insert(0, p)

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'config.settings')
import django  # noqa: E402
django.setup()

from rest_framework.test import APITestCase  # noqa: E402
from django.core.management import call_command  # noqa: E402

try:
    from apps.accounts.models import User  # noqa: E402
    from apps.organizations.models import Organization  # noqa: E402
    from apps.integrations.models import Integration  # noqa: E402
except (ImportError, ModuleNotFoundError):
    from backend.apps.accounts.models import User  # type: ignore # noqa: E402
    from backend.apps.organizations.models import Organization  # type: ignore # noqa: E402
    from backend.apps.integrations.models import Integration  # type: ignore # noqa: E402


class ApiEndpointsTestCase(APITestCase):
    client: Any
    admin_user: Any
    org: Any

    def setUp(self) -> None:
        super().setUp()
        call_command('seed_demo_data', verbosity=0)
        self.admin_user = User.objects.get(email='admin@flowpilot.ai')
        self.org = Organization.objects.get(slug='acme-global')
        self.client.force_authenticate(user=self.admin_user)

    def test_api_endpoints_suite(self) -> None:
        # 1. Test Agents Endpoint
        agents_resp: Any = self.client.get(f"/api/v1/agents/?organization_id={self.org.id}")
        self.assertEqual(agents_resp.status_code, 200)
        self.assertGreaterEqual(len(agents_resp.data["results"]), 6)

        # 2. Test Workflows Endpoint
        wf_resp: Any = self.client.get(f"/api/v1/workflows/?organization_id={self.org.id}")
        self.assertEqual(wf_resp.status_code, 200)
        self.assertGreaterEqual(len(wf_resp.data["results"]), 1)

        # 3. Test Integrations Endpoint
        int_resp: Any = self.client.get(f"/api/v1/integrations/?organization_id={self.org.id}")
        self.assertEqual(int_resp.status_code, 200)
        self.assertGreaterEqual(len(int_resp.data["results"]), 4)
        self.assertTrue(Integration.objects.filter(organization=self.org).exists())

        # 4. Test Analytics Overview
        analytics_resp: Any = self.client.get(f"/api/v1/analytics/overview/?organization_id={self.org.id}")
        self.assertEqual(analytics_resp.status_code, 200)
        self.assertIn("total_workflows", analytics_resp.data)
        self.assertIn("estimated_hours_saved", analytics_resp.data)

        # 5. Test Knowledge Semantic Search
        search_resp: Any = self.client.post("/api/v1/knowledge/search/", {
            "query": "goodwill credit delay policy",
            "organization_id": str(self.org.id)
        }, format="json")
        self.assertEqual(search_resp.status_code, 200)
        self.assertGreaterEqual(search_resp.data["total_matches"], 1)
        self.assertIn("goodwill credit", search_resp.data["results"][0]["content"])

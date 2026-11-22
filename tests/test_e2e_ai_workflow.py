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

from django.test import TestCase  # noqa: E402
from django.core.management import call_command  # noqa: E402

try:
    from apps.accounts.models import User  # noqa: E402
    from apps.organizations.models import Organization  # noqa: E402
    from apps.workflows.models import Workflow, WorkflowRun  # noqa: E402
    from apps.approvals.models import Approval  # noqa: E402
    from apps.workflows.runner import execute_workflow_run, resume_workflow_run  # noqa: E402
except (ImportError, ModuleNotFoundError):
    from backend.apps.accounts.models import User  # type: ignore # noqa: E402
    from backend.apps.organizations.models import Organization  # type: ignore # noqa: E402
    from backend.apps.workflows.models import Workflow, WorkflowRun  # type: ignore # noqa: E402
    from backend.apps.approvals.models import Approval  # type: ignore # noqa: E402
    from backend.apps.workflows.runner import execute_workflow_run, resume_workflow_run  # type: ignore # noqa: E402


class EndToEndAIWorkflowTestCase(TestCase):
    org: Any
    admin_user: Any
    wf: Any

    def setUp(self) -> None:
        super().setUp()
        call_command('seed_demo_data', verbosity=0)
        self.org = Organization.objects.get(slug='acme-global')
        self.admin_user = User.objects.get(email='admin@flowpilot.ai')
        self.wf = Workflow.objects.get(name='Customer Complaint Resolution & Escalation')

    def test_end_to_end_complaint_automation_workflow(self) -> None:
        """
        End-to-End Business Automation Scenario Test:
        A manager enters:
        'Find all customers who complained about delayed orders, check their CRM records,
         prepare apology emails and schedule follow-up meetings.'
        """
        # 1. Trigger Workflow Run
        run = WorkflowRun.objects.create(
            workflow=self.wf,
            organization=self.org,
            triggered_by=self.admin_user,
            status='RUNNING',
            original_request="Find all customers who complained about delayed orders, check their CRM records, prepare apology emails and schedule follow-up meetings.",
            thread_id=f"test-thread-{uuid.uuid4().hex[:10]}"
        )

        # 2. Execute via LangGraph Engine
        execute_workflow_run(run)
        run.refresh_from_db()

        # Verify execution paused at Human Approval Gate
        self.assertEqual(run.status, 'PAUSED_FOR_APPROVAL')

        # Verify Approvals were created
        pending_approvals = Approval.objects.filter(workflow_run=run, status='PENDING')
        self.assertGreater(pending_approvals.count(), 0)

        for appr in pending_approvals:
            self.assertIn(appr.risk_level, ['MEDIUM', 'HIGH', 'CRITICAL'])
            self.assertTrue('email_draft' in appr.payload or 'outbound_recipient' in appr.proposed_changes)
            # 3. Simulate Human Manager Review and Approval
            appr.status = 'APPROVED'
            appr.approved_by = self.admin_user
            appr.save()

        # 4. Resume Workflow Run after Manager Approval
        resume_workflow_run(run)
        run.refresh_from_db()

        # 5. Verify Workflow Run completed successfully
        self.assertEqual(run.status, 'COMPLETED')
        self.assertTrue(bool(run.execution_report))
        self.assertIn("Alice Smith", run.execution_report)
        self.assertIn("Bob Lee", run.execution_report)
        self.assertIn("COMPLETED & VERIFIED", run.execution_report)

        # 6. Verify Tasks were completed and verified
        completed_tasks = run.tasks.filter(status='COMPLETED')
        self.assertGreaterEqual(completed_tasks.count(), 5)

        # 7. Verify Receipts in Event Trail
        events = run.events.all()
        event_types = [e.event_type for e in events]
        self.assertIn('APPROVAL_REQUIRED', event_types)
        self.assertIn('WORKFLOW_RESUMED', event_types)
        self.assertIn('WORKFLOW_COMPLETED', event_types)

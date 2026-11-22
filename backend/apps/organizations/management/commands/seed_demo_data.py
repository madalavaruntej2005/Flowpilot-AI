from django.core.management.base import BaseCommand
from django.utils import timezone
from apps.accounts.models import User, Role
from apps.organizations.models import Organization, OrganizationMembership
from apps.agents.models import Agent, AgentTool
from apps.integrations.models import Integration, IntegrationCredential
from apps.workflows.models import Workflow, WorkflowNode
from apps.knowledge.models import KnowledgeDocument, DocumentChunk
from apps.integrations.crypto import encrypt_secret

class Command(BaseCommand):
    help = 'Seeds initial demonstration data for FlowPilot AI'

    def handle(self, *args, **options):
        self.stdout.write("Seeding roles...")
        admin_role, _ = Role.objects.get_or_create(
            name=Role.ADMIN,
            defaults={'description': 'Full administrative control over organization, users, and integrations'}
        )
        manager_role, _ = Role.objects.get_or_create(
            name=Role.MANAGER,
            defaults={'description': 'Workflow manager with authority to review and approve sensitive actions'}
        )
        employee_role, _ = Role.objects.get_or_create(
            name=Role.EMPLOYEE,
            defaults={'description': 'Standard employee with permission to submit automation requests'}
        )

        self.stdout.write("Seeding default organization...")
        org, _ = Organization.objects.get_or_create(
            slug='acme-global',
            defaults={
                'name': 'Acme Global Operations',
                'domain': 'acmeglobal.com',
                'is_active': True,
                'settings': {'timezone': 'America/New_York', 'require_manager_approval': True}
            }
        )

        self.stdout.write("Seeding users...")
        admin_user = User.objects.filter(email='admin@flowpilot.ai').first()
        if not admin_user:
            admin_user = User.objects.create_superuser(
                email='admin@flowpilot.ai',
                password='FlowPilot2026!',
                full_name='Alex Rivera (Admin)'
            )
        OrganizationMembership.objects.get_or_create(
            organization=org,
            user=admin_user,
            defaults={'role': admin_role}
        )

        manager_user = User.objects.filter(email='manager@flowpilot.ai').first()
        if not manager_user:
            manager_user = User.objects.create_user(
                email='manager@flowpilot.ai',
                password='FlowPilot2026!',
                full_name='Sarah Chen (Ops Manager)'
            )
        OrganizationMembership.objects.get_or_create(
            organization=org,
            user=manager_user,
            defaults={'role': manager_role}
        )

        self.stdout.write("Seeding multi-agent collective...")
        agents_data = [
            {
                "name": "Supervisor Agent",
                "agent_type": Agent.SUPERVISOR,
                "description": "Orchestrates multi-agent business workflows, analyzes natural-language intent, manages DAG execution, and synthesizes final reports.",
                "system_prompt": "You are the FlowPilot Supervisor Agent. Deconstruct complex business requests into actionable subtasks.",
                "tools": ["create_plan", "synthesize_report"]
            },
            {
                "name": "Email Agent",
                "agent_type": Agent.EMAIL,
                "description": "Searches authorized Gmail threads, classifies incoming customer messages, extracts structured order entities, and dispatches approved apology emails.",
                "system_prompt": "You are the Email Agent. Connect to Gmail securely. Never send an outbound email without human approval.",
                "tools": ["search_emails", "get_email_details", "classify_email", "extract_customer_information", "create_email_draft", "send_approved_email"]
            },
            {
                "name": "CRM Agent",
                "agent_type": Agent.CRM,
                "description": "Searches HubSpot contacts and companies, identifies lifetime value, order histories, and logs customer case activities.",
                "system_prompt": "You are the CRM Agent. Retrieve accurate customer CRM context from HubSpot.",
                "tools": ["search_contacts", "get_contact_details", "search_companies", "get_customer_history", "update_contact", "create_crm_activity"]
            },
            {
                "name": "Calendar Agent",
                "agent_type": Agent.CALENDAR,
                "description": "Inspects team availability on Google Calendar, recommends optimal meeting slots, and books approved customer escalation sessions.",
                "system_prompt": "You are the Calendar Agent. Ensure conflict-free calendar booking.",
                "tools": ["get_calendar_events", "check_calendar_availability", "suggest_meeting_slots", "create_meeting", "update_meeting"]
            },
            {
                "name": "Task Agent",
                "agent_type": Agent.TASK,
                "description": "Creates internal business tasks, assigns logistics investigations to team members, sets deadlines, and generates progress summaries.",
                "system_prompt": "You are the Task Agent. Track operational follow-ups diligently.",
                "tools": ["create_task", "assign_task", "update_task_status", "list_tasks", "generate_task_summary"]
            },
            {
                "name": "Verification Agent",
                "agent_type": Agent.VERIFICATION,
                "description": "Validates all agent outputs, ensures zero unverified external mutations, inspects provider transaction receipts, and prevents false success reporting.",
                "system_prompt": "You are the Verification Agent. Audit all tool returns strictly.",
                "tools": ["validate_agent_output", "verify_external_action", "check_compliance"]
            }
        ]

        for ag in agents_data:
            agent_obj, _ = Agent.objects.update_or_create(
                organization=org,
                name=ag["name"],
                defaults={
                    "agent_type": ag["agent_type"],
                    "description": ag["description"],
                    "system_prompt": ag["system_prompt"],
                    "model_name": "gpt-4o",
                    "temperature": 0.1,
                    "is_active": True
                }
            )
            for tool_name in ag["tools"]:
                requires_appr = tool_name in ["send_approved_email", "create_meeting", "update_contact"]
                AgentTool.objects.get_or_create(
                    agent=agent_obj,
                    name=tool_name,
                    defaults={
                        "tool_type": f"{ag['name']}_tool",
                        "description": f"Executable capability for {tool_name}",
                        "requires_approval": requires_appr
                    }
                )

        self.stdout.write("Seeding integrations...")
        integrations_data = [
            (Integration.GMAIL, "support@acmeglobal.com"),
            (Integration.GOOGLE_CALENDAR, "support@acmeglobal.com"),
            (Integration.HUBSPOT, "hubspot-admin@acmeglobal.com"),
            (Integration.SLACK, "notifications@acmeglobal.slack.com"),
        ]

        for provider, email in integrations_data:
            integ, _ = Integration.objects.update_or_create(
                organization=org,
                provider=provider,
                defaults={
                    "account_email": email,
                    "is_connected": True,
                    "health_status": "HEALTHY",
                    "last_synced_at": timezone.now(),
                    "config": {"mode": "SANDBOX_VERIFIED"}
                }
            )
            IntegrationCredential.objects.update_or_create(
                integration=integ,
                defaults={
                    "encrypted_access_token": encrypt_secret(f"demo-access-token-{provider.lower()}"),
                    "encrypted_refresh_token": encrypt_secret(f"demo-refresh-token-{provider.lower()}"),
                    "scopes": ["read", "write"]
                }
            )

        self.stdout.write("Seeding default workflow...")
        wf, _ = Workflow.objects.get_or_create(
            organization=org,
            name="Customer Complaint Resolution & Escalation",
            defaults={
                "description": "Automated pipeline: scans complaint emails, queries CRM, drafts apologies, checks calendar, requests manager approval, dispatches emails, and verifies receipts.",
                "trigger_type": "MANUAL",
                "graph_definition": {
                    "nodes": [
                        {"id": "1", "type": "agent", "data": {"label": "Supervisor Intent Decomposer"}},
                        {"id": "2", "type": "agent", "data": {"label": "Email Complaint Scanner"}},
                        {"id": "3", "type": "agent", "data": {"label": "HubSpot CRM Enrichment"}},
                        {"id": "4", "type": "agent", "data": {"label": "Google Calendar Slot Finder"}},
                        {"id": "5", "type": "approval", "data": {"label": "Manager Approval Gate (HITL)"}},
                        {"id": "6", "type": "agent", "data": {"label": "Dispatch Outbound Communications"}},
                        {"id": "7", "type": "agent", "data": {"label": "Verification & Receipt Audit"}},
                    ],
                    "edges": [
                        {"id": "e1-2", "source": "1", "target": "2"},
                        {"id": "e2-3", "source": "2", "target": "3"},
                        {"id": "e3-4", "source": "3", "target": "4"},
                        {"id": "e4-5", "source": "4", "target": "5"},
                        {"id": "e5-6", "source": "5", "target": "6"},
                        {"id": "e6-7", "source": "6", "target": "7"},
                    ]
                },
                "is_active": True
            }
        )

        self.stdout.write("Seeding knowledge base document...")
        doc, _ = KnowledgeDocument.objects.update_or_create(
            organization=org,
            title="Enterprise Customer Care & Fulfillment SOP",
            defaults={
                "content": (
                    "FlowPilot Customer Care Standard Operating Procedure:\n\n"
                    "1. Order Delays: When an order is delayed over 7 days, tier-1 customers receive an automatic $100 goodwill credit "
                    "and a dedicated follow-up meeting with their account executive.\n"
                    "2. Outbound Communications: All apology emails must be vetted by an operations manager before sending.\n"
                    "3. Confidentiality: Customer CRM history is strictly restricted to assigned accounts.\n"
                    "4. Resolution SLA: Internal warehouse investigation tasks must be assigned within 2 hours of complaint detection."
                ),
                "file_type": "text/markdown",
                "file_size": 840,
                "status": "INDEXED"
            }
        )
        DocumentChunk.objects.filter(document=doc).delete()
        DocumentChunk.objects.create(
            document=doc,
            chunk_index=0,
            content=doc.content,
            metadata={"source": doc.title}
        )

        self.stdout.write(self.style.SUCCESS("Demo data successfully seeded for FlowPilot AI!"))

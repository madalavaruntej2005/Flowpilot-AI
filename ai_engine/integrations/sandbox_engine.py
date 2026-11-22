import uuid
from datetime import datetime, timedelta
from typing import List, Dict, Any, Optional

class SandboxState:
    """
    High-fidelity deterministic sandbox data store for enterprise SaaS integrations.
    Provides realistic scenarios (such as customer complaints about delayed orders)
    for zero-credential local development and continuous testing.
    """
    def __init__(self):
        self.reset()

    def reset(self):
        self.emails = [
            {
                "id": "msg-complaint-101",
                "thread_id": "thread-101",
                "from": "Alice Smith <alice.smith@acmecorp.com>",
                "to": "support@flowpilot.ai",
                "subject": "URGENT: Order #ORD-101 Delayed for 12 days",
                "date": (datetime.now() - timedelta(hours=4)).isoformat(),
                "snippet": "I am writing to express my severe frustration. Order #ORD-101 has been delayed for nearly two weeks with zero updates...",
                "body": (
                    "Dear Support Team,\n\n"
                    "I placed order #ORD-101 on November 10th for 50 licenses of Enterprise Suite. "
                    "It has been delayed for 12 days and our deployment is blocked. "
                    "This is unacceptable for our business operations. I need an immediate update, "
                    "an apology explanation, and a meeting with our account executive.\n\n"
                    "Best regards,\nAlice Smith\nDirector of IT, Acme Corp\nalice.smith@acmecorp.com"
                ),
                "customer_name": "Alice Smith",
                "customer_email": "alice.smith@acmecorp.com",
                "order_id": "ORD-101",
                "category": "COMPLAINT_DELAYED_ORDER",
                "urgency": "HIGH"
            },
            {
                "id": "msg-complaint-102",
                "thread_id": "thread-102",
                "from": "Bob Lee <bob.lee@vertextech.io>",
                "to": "support@flowpilot.ai",
                "subject": "Delayed shipment and missing tracking for Order #ORD-102",
                "date": (datetime.now() - timedelta(hours=7)).isoformat(),
                "snippet": "Our order #ORD-102 was supposed to arrive last Monday. We still have not received the hardware...",
                "body": (
                    "Hello FlowPilot Support,\n\n"
                    "Our company ordered hardware pack #ORD-102 two weeks ago. "
                    "The promised delivery date was last Monday, but the tracking number shows stalled at depot. "
                    "Please investigate this delay immediately and schedule a brief call with us to resolve.\n\n"
                    "Thank you,\nBob Lee\nVP of Operations, Vertex Tech\nbob.lee@vertextech.io"
                ),
                "customer_name": "Bob Lee",
                "customer_email": "bob.lee@vertextech.io",
                "order_id": "ORD-102",
                "category": "COMPLAINT_DELAYED_ORDER",
                "urgency": "HIGH"
            }
        ]

        self.contacts = [
            {
                "id": "hs-contact-501",
                "email": "alice.smith@acmecorp.com",
                "firstname": "Alice",
                "lastname": "Smith",
                "company": "Acme Corp",
                "lifecycle_stage": "customer",
                "tier": "Tier-1 Enterprise VIP",
                "arr": "$120,000",
                "total_orders": 8,
                "notes": "Longstanding high-value client. Critical renewal in Q1.",
                "last_order_status": "Delayed at distribution center",
            },
            {
                "id": "hs-contact-502",
                "email": "bob.lee@vertextech.io",
                "firstname": "Bob",
                "lastname": "Lee",
                "company": "Vertex Tech",
                "lifecycle_stage": "customer",
                "tier": "Strategic Growth",
                "arr": "$45,000",
                "total_orders": 3,
                "notes": "Expanding team from 50 to 200 members.",
                "last_order_status": "Courier tracking issue",
            }
        ]

        self.calendar_events = [
            {
                "id": "cal-evt-existing-1",
                "summary": "Team Weekly Sync",
                "start": (datetime.now() + timedelta(days=1)).replace(hour=9, minute=0).isoformat(),
                "end": (datetime.now() + timedelta(days=1)).replace(hour=10, minute=0).isoformat(),
            }
        ]

        self.sent_emails = []
        self.created_meetings = []
        self.crm_activities = []
        self.slack_messages = []

# Global singleton sandbox
sandbox_store = SandboxState()

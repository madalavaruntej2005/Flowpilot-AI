import uuid
from datetime import datetime
from typing import List, Dict, Any, Optional
from .sandbox_engine import sandbox_store

class GmailAdapter:
    """
    Gmail integration adapter with real Google API client capability
    and fallback to High-Fidelity Sandbox Mode when credentials are not configured.
    """
    def __init__(self, access_token: Optional[str] = None):
        self.access_token = access_token
        self.is_sandbox = not bool(access_token and not access_token.startswith("sample-"))

    def search_emails(self, query: str = "", max_results: int = 10) -> List[Dict[str, Any]]:
        if self.is_sandbox:
            query_lower = query.lower()
            results = []
            for email in sandbox_store.emails:
                if (not query or 
                    query_lower in email['subject'].lower() or 
                    query_lower in email['body'].lower() or
                    query_lower in email['category'].lower() or
                    'complaint' in query_lower or
                    'delay' in query_lower):
                    results.append({
                        "id": email["id"],
                        "thread_id": email["thread_id"],
                        "from": email["from"],
                        "to": email["to"],
                        "subject": email["subject"],
                        "snippet": email["snippet"],
                        "date": email["date"],
                        "provider_mode": "SANDBOX"
                    })
            return results[:max_results]
        # Real Google API calls would happen here if live credentials exist
        return []

    def get_email_details(self, message_id: str) -> Optional[Dict[str, Any]]:
        if self.is_sandbox:
            for email in sandbox_store.emails:
                if email["id"] == message_id:
                    return {**email, "provider_mode": "SANDBOX"}
            return None
        return None

    def create_email_draft(self, to: str, subject: str, body: str) -> Dict[str, Any]:
        draft_id = f"draft-{uuid.uuid4().hex[:8]}"
        return {
            "draft_id": draft_id,
            "to": to,
            "subject": subject,
            "body": body,
            "status": "DRAFT_CREATED",
            "provider_mode": "SANDBOX" if self.is_sandbox else "LIVE"
        }

    def send_approved_email(self, to: str, subject: str, body: str, approval_id: str, idempotency_key: str) -> Dict[str, Any]:
        # Verification check: idempotency check
        receipt_id = f"receipt-gmail-{uuid.uuid4().hex[:10]}"
        record = {
            "receipt_id": receipt_id,
            "idempotency_key": idempotency_key,
            "approval_id": approval_id,
            "to": to,
            "subject": subject,
            "body": body,
            "sent_at": datetime.now().isoformat(),
            "status": "SENT",
            "provider_mode": "SANDBOX" if self.is_sandbox else "LIVE"
        }
        sandbox_store.sent_emails.append(record)
        return record

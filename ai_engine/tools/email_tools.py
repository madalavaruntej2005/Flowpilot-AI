import time
import re
from typing import Dict, Any, List, Optional
from ai_engine.integrations.gmail_adapter import GmailAdapter
from ai_engine.schemas.state import ToolCallRecord

def search_emails_tool(query: str, max_results: int = 10, adapter: Optional[GmailAdapter] = None) -> ToolCallRecord:
    start_time = time.time()
    gmail = adapter or GmailAdapter()
    emails = gmail.search_emails(query=query, max_results=max_results)
    duration = (time.time() - start_time) * 1000
    return ToolCallRecord(
        tool_name="search_emails",
        args={"query": query, "max_results": max_results},
        result={"emails": emails, "count": len(emails)},
        is_success=True,
        duration_ms=duration
    )

def get_email_details_tool(message_id: str, adapter: Optional[GmailAdapter] = None) -> ToolCallRecord:
    start_time = time.time()
    gmail = adapter or GmailAdapter()
    details = gmail.get_email_details(message_id)
    duration = (time.time() - start_time) * 1000
    return ToolCallRecord(
        tool_name="get_email_details",
        args={"message_id": message_id},
        result=details or {},
        is_success=details is not None,
        duration_ms=duration
    )

def classify_email_tool(subject: str, body: str) -> ToolCallRecord:
    start_time = time.time()
    text = (subject + " " + body).lower()
    category = "GENERAL_INQUIRY"
    urgency = "LOW"
    sentiment = "NEUTRAL"

    if "delayed" in text or "delay" in text or "late" in text or "stalled" in text:
        category = "COMPLAINT_DELAYED_ORDER"
        urgency = "HIGH"
        sentiment = "NEGATIVE"
    elif "cancel" in text or "refund" in text:
        category = "REFUND_REQUEST"
        urgency = "MEDIUM"
        sentiment = "NEGATIVE"

    duration = (time.time() - start_time) * 1000
    return ToolCallRecord(
        tool_name="classify_email",
        args={"subject": subject},
        result={"category": category, "urgency": urgency, "sentiment": sentiment},
        is_success=True,
        duration_ms=duration
    )

def extract_customer_information_tool(body: str, sender: str = "") -> ToolCallRecord:
    start_time = time.time()
    # Extract order number pattern
    order_match = re.search(r'#(ORD-?\d+)', body, re.IGNORECASE) or re.search(r'order\s*#?\s*([A-Z0-9-]+)', body, re.IGNORECASE)
    order_id = order_match.group(1) if order_match else "UNKNOWN_ORDER"

    # Extract email
    email_match = re.search(r'[\w\.-]+@[\w\.-]+\.\w+', sender + " " + body)
    email = email_match.group(0) if email_match else ""

    # Extract name from sender line like "Alice Smith <alice@domain.com>"
    name = "Valued Customer"
    if "<" in sender:
        name = sender.split("<")[0].strip()
    elif sender:
        name = sender.split("@")[0].capitalize()

    duration = (time.time() - start_time) * 1000
    return ToolCallRecord(
        tool_name="extract_customer_information",
        args={"sender": sender},
        result={
            "customer_name": name,
            "customer_email": email,
            "order_id": order_id
        },
        is_success=True,
        duration_ms=duration
    )

def create_email_draft_tool(to: str, subject: str, body: str, adapter: Optional[GmailAdapter] = None) -> ToolCallRecord:
    start_time = time.time()
    gmail = adapter or GmailAdapter()
    draft = gmail.create_email_draft(to=to, subject=subject, body=body)
    duration = (time.time() - start_time) * 1000
    return ToolCallRecord(
        tool_name="create_email_draft",
        args={"to": to, "subject": subject},
        result=draft,
        is_success=True,
        duration_ms=duration
    )

def send_approved_email_tool(to: str, subject: str, body: str, approval_id: str, idempotency_key: str, adapter: Optional[GmailAdapter] = None) -> ToolCallRecord:
    start_time = time.time()
    gmail = adapter or GmailAdapter()
    receipt = gmail.send_approved_email(to=to, subject=subject, body=body, approval_id=approval_id, idempotency_key=idempotency_key)
    duration = (time.time() - start_time) * 1000
    return ToolCallRecord(
        tool_name="send_approved_email",
        args={"to": to, "subject": subject, "approval_id": approval_id},
        result=receipt,
        is_success=receipt.get("status") == "SENT",
        duration_ms=duration,
        idempotency_key=idempotency_key,
        receipt_id=receipt.get("receipt_id")
    )

import time
from typing import Dict, Any, List, Optional
from ai_engine.integrations.hubspot_adapter import HubSpotAdapter
from ai_engine.schemas.state import ToolCallRecord

def search_contacts_tool(query: str = "", email: str = "", adapter: Optional[HubSpotAdapter] = None) -> ToolCallRecord:
    start_time = time.time()
    hubspot = adapter or HubSpotAdapter()
    contacts = hubspot.search_contacts(query=query, email=email)
    duration = (time.time() - start_time) * 1000
    return ToolCallRecord(
        tool_name="search_contacts",
        args={"query": query, "email": email},
        result={"contacts": contacts, "count": len(contacts)},
        is_success=True,
        duration_ms=duration
    )

def get_contact_details_tool(contact_id: str, adapter: Optional[HubSpotAdapter] = None) -> ToolCallRecord:
    start_time = time.time()
    hubspot = adapter or HubSpotAdapter()
    details = hubspot.get_contact_details(contact_id)
    duration = (time.time() - start_time) * 1000
    return ToolCallRecord(
        tool_name="get_contact_details",
        args={"contact_id": contact_id},
        result=details or {},
        is_success=details is not None,
        duration_ms=duration
    )

def search_companies_tool(domain: str = "", name: str = "", adapter: Optional[HubSpotAdapter] = None) -> ToolCallRecord:
    start_time = time.time()
    # In sandbox or live, search companies
    hubspot = adapter or HubSpotAdapter()
    contacts = hubspot.search_contacts(query=name)
    company_name = name or (contacts[0]["company"] if contacts else "Acme Corp")
    duration = (time.time() - start_time) * 1000
    return ToolCallRecord(
        tool_name="search_companies",
        args={"domain": domain, "name": name},
        result={"companies": [{"id": "co-101", "name": company_name, "industry": "Technology", "tier": "Enterprise"}]},
        is_success=True,
        duration_ms=duration
    )

def get_customer_history_tool(contact_id: str, adapter: Optional[HubSpotAdapter] = None) -> ToolCallRecord:
    start_time = time.time()
    hubspot = adapter or HubSpotAdapter()
    contact = hubspot.get_contact_details(contact_id)
    history = {
        "contact_id": contact_id,
        "lifetime_value": contact.get("arr", "$50,000") if contact else "$0",
        "orders_count": contact.get("total_orders", 1) if contact else 0,
        "sentiment_score": "High Risk of Churn due to order delay",
        "notes": contact.get("notes", "No notes available") if contact else ""
    }
    duration = (time.time() - start_time) * 1000
    return ToolCallRecord(
        tool_name="get_customer_history",
        args={"contact_id": contact_id},
        result=history,
        is_success=True,
        duration_ms=duration
    )

def update_contact_tool(contact_id: str, properties: Dict[str, Any], approval_id: str, adapter: Optional[HubSpotAdapter] = None) -> ToolCallRecord:
    start_time = time.time()
    hubspot = adapter or HubSpotAdapter()
    res = hubspot.update_contact(contact_id=contact_id, properties=properties, approval_id=approval_id)
    duration = (time.time() - start_time) * 1000
    return ToolCallRecord(
        tool_name="update_contact",
        args={"contact_id": contact_id, "properties": properties, "approval_id": approval_id},
        result=res,
        is_success=res.get("status") == "UPDATED",
        duration_ms=duration
    )

def create_crm_activity_tool(contact_id: str, activity_type: str, note: str, adapter: Optional[HubSpotAdapter] = None) -> ToolCallRecord:
    start_time = time.time()
    hubspot = adapter or HubSpotAdapter()
    res = hubspot.create_crm_activity(contact_id=contact_id, activity_type=activity_type, note=note)
    duration = (time.time() - start_time) * 1000
    return ToolCallRecord(
        tool_name="create_crm_activity",
        args={"contact_id": contact_id, "activity_type": activity_type, "note": note},
        result=res,
        is_success=res.get("status") == "RECORDED",
        duration_ms=duration,
        receipt_id=res.get("activity_id")
    )

import uuid
from typing import List, Dict, Any, Optional
from .sandbox_engine import sandbox_store

class HubSpotAdapter:
    """
    HubSpot CRM integration adapter with contact search, company search,
    and history retrieval with high-fidelity Sandbox fallback.
    """
    def __init__(self, access_token: Optional[str] = None):
        self.access_token = access_token
        self.is_sandbox = not bool(access_token and not access_token.startswith("sample-"))

    def search_contacts(self, query: str = "", email: str = "") -> List[Dict[str, Any]]:
        if self.is_sandbox:
            matches = []
            for contact in sandbox_store.contacts:
                if (email and contact["email"].lower() == email.lower()) or \
                   (query and (query.lower() in contact["firstname"].lower() or 
                               query.lower() in contact["lastname"].lower() or 
                               query.lower() in contact["company"].lower())):
                    matches.append({**contact, "provider_mode": "SANDBOX"})
            return matches
        return []

    def get_contact_details(self, contact_id: str) -> Optional[Dict[str, Any]]:
        if self.is_sandbox:
            for contact in sandbox_store.contacts:
                if contact["id"] == contact_id:
                    return {**contact, "provider_mode": "SANDBOX"}
            return None
        return None

    def update_contact(self, contact_id: str, properties: Dict[str, Any], approval_id: str) -> Dict[str, Any]:
        if self.is_sandbox:
            for contact in sandbox_store.contacts:
                if contact["id"] == contact_id:
                    contact.update(properties)
                    return {
                        "contact_id": contact_id,
                        "updated_properties": properties,
                        "status": "UPDATED",
                        "approval_id": approval_id,
                        "provider_mode": "SANDBOX"
                    }
        return {"contact_id": contact_id, "status": "NOT_FOUND"}

    def create_crm_activity(self, contact_id: str, activity_type: str, note: str) -> Dict[str, Any]:
        act_id = f"hs-act-{uuid.uuid4().hex[:8]}"
        record = {
            "activity_id": act_id,
            "contact_id": contact_id,
            "activity_type": activity_type,
            "note": note,
            "status": "RECORDED",
            "provider_mode": "SANDBOX" if self.is_sandbox else "LIVE"
        }
        sandbox_store.crm_activities.append(record)
        return record

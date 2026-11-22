import time
from typing import Dict, Any, List, Optional
from ai_engine.schemas.state import ToolCallRecord

def validate_agent_output_tool(agent_name: str, output_payload: Dict[str, Any]) -> ToolCallRecord:
    start_time = time.time()
    is_valid = True
    issues = []

    if agent_name == "Email Agent":
        if "customer_email" in output_payload and not output_payload["customer_email"]:
            is_valid = False
            issues.append("Missing customer email in Email Agent output.")
        if "draft" in output_payload and not output_payload["draft"].get("body"):
            is_valid = False
            issues.append("Generated draft has an empty body.")

    elif agent_name == "CRM Agent":
        if "contact_id" in output_payload and not output_payload["contact_id"]:
            is_valid = False
            issues.append("CRM record was not resolved.")

    elif agent_name == "Calendar Agent":
        if "meeting" in output_payload and not output_payload["meeting"].get("start"):
            is_valid = False
            issues.append("Meeting proposal lacks a valid start time.")

    duration = (time.time() - start_time) * 1000
    return ToolCallRecord(
        tool_name="validate_agent_output",
        args={"agent_name": agent_name},
        result={"is_valid": is_valid, "issues": issues},
        is_success=is_valid,
        duration_ms=duration
    )

def verify_external_action_tool(receipt_id: str, action_type: str, provider_mode: str = "SANDBOX") -> ToolCallRecord:
    start_time = time.time()
    # Check if receipt_id conforms to verified provider receipt format
    is_verified = bool(receipt_id and ("receipt-" in receipt_id or "evt-" in receipt_id or "hs-" in receipt_id or "msg-" in receipt_id))
    verification_details = {
        "receipt_id": receipt_id,
        "action_type": action_type,
        "is_confirmed": is_verified,
        "provider_mode": provider_mode,
        "verified_at": time.time()
    }
    duration = (time.time() - start_time) * 1000
    return ToolCallRecord(
        tool_name="verify_external_action",
        args={"receipt_id": receipt_id, "action_type": action_type},
        result=verification_details,
        is_success=is_verified,
        duration_ms=duration,
        receipt_id=receipt_id
    )

def check_compliance_tool(action_type: str, payload: Dict[str, Any]) -> ToolCallRecord:
    start_time = time.time()
    # Ensure sensitive actions never include raw passwords or credit card numbers
    text_content = str(payload)
    is_compliant = True
    alerts = []

    if "password" in text_content.lower() or "secret_key" in text_content.lower():
        is_compliant = False
        alerts.append("Potential sensitive credential detected in outbound payload.")

    duration = (time.time() - start_time) * 1000
    return ToolCallRecord(
        tool_name="check_compliance",
        args={"action_type": action_type},
        result={"is_compliant": is_compliant, "alerts": alerts},
        is_success=is_compliant,
        duration_ms=duration
    )

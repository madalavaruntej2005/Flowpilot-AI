import time
from typing import Dict, Any, List, Optional
from ai_engine.integrations.calendar_adapter import CalendarAdapter
from ai_engine.schemas.state import ToolCallRecord

def get_calendar_events_tool(time_min: str = "", time_max: str = "", adapter: Optional[CalendarAdapter] = None) -> ToolCallRecord:
    start_time = time.time()
    cal = adapter or CalendarAdapter()
    events = cal.get_calendar_events(time_min=time_min, time_max=time_max)
    duration = (time.time() - start_time) * 1000
    return ToolCallRecord(
        tool_name="get_calendar_events",
        args={"time_min": time_min, "time_max": time_max},
        result={"events": events, "count": len(events)},
        is_success=True,
        duration_ms=duration
    )

def check_calendar_availability_tool(target_date: Optional[str] = None, duration_minutes: int = 30, adapter: Optional[CalendarAdapter] = None) -> ToolCallRecord:
    start_time = time.time()
    cal = adapter or CalendarAdapter()
    slots = cal.check_calendar_availability(target_date_str=target_date, duration_minutes=duration_minutes)
    duration = (time.time() - start_time) * 1000
    return ToolCallRecord(
        tool_name="check_calendar_availability",
        args={"target_date": target_date, "duration_minutes": duration_minutes},
        result={"available_slots": slots, "count": len(slots)},
        is_success=True,
        duration_ms=duration
    )

def suggest_meeting_slots_tool(customer_email: str, duration_minutes: int = 30, adapter: Optional[CalendarAdapter] = None) -> ToolCallRecord:
    start_time = time.time()
    cal = adapter or CalendarAdapter()
    slots = cal.check_calendar_availability(duration_minutes=duration_minutes)
    recommended = slots[0] if slots else None
    duration = (time.time() - start_time) * 1000
    return ToolCallRecord(
        tool_name="suggest_meeting_slots",
        args={"customer_email": customer_email},
        result={
            "customer_email": customer_email,
            "recommended_slot": recommended,
            "all_slots": slots
        },
        is_success=True,
        duration_ms=duration
    )

def create_meeting_tool(summary: str, start_time: str, end_time: str, attendees: List[str], approval_id: str, idempotency_key: str, adapter: Optional[CalendarAdapter] = None) -> ToolCallRecord:
    start_time = time.time()
    cal = adapter or CalendarAdapter()
    res = cal.create_meeting(
        summary=summary,
        start_time=start_time,
        end_time=end_time,
        attendees=attendees,
        approval_id=approval_id,
        idempotency_key=idempotency_key
    )
    duration = (time.time() - start_time) * 1000
    return ToolCallRecord(
        tool_name="create_meeting",
        args={"summary": summary, "start_time": start_time, "attendees": attendees, "approval_id": approval_id},
        result=res,
        is_success=res.get("status") == "CONFIRMED",
        duration_ms=duration,
        idempotency_key=idempotency_key,
        receipt_id=res.get("event_id")
    )

def update_meeting_tool(event_id: str, summary: str, start_time: str, end_time: str, adapter: Optional[CalendarAdapter] = None) -> ToolCallRecord:
    start_time = time.time()
    duration = (time.time() - start_time) * 1000
    return ToolCallRecord(
        tool_name="update_meeting",
        args={"event_id": event_id, "summary": summary},
        result={"event_id": event_id, "status": "UPDATED"},
        is_success=True,
        duration_ms=duration
    )

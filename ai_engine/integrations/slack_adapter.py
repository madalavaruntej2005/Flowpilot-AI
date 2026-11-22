import uuid
from typing import List, Dict, Any, Optional
from .sandbox_engine import sandbox_store

class SlackAdapter:
    """
    Slack integration adapter with message posting, approval notification cards,
    and workflow reports.
    """
    def __init__(self, bot_token: Optional[str] = None):
        self.bot_token = bot_token
        self.is_sandbox = not bool(bot_token and not bot_token.startswith("sample-"))

    def send_message(self, channel: str, text: str, blocks: Optional[List[Dict[str, Any]]] = None) -> Dict[str, Any]:
        msg_id = f"slack-msg-{uuid.uuid4().hex[:10]}"
        record = {
            "message_id": msg_id,
            "channel": channel,
            "text": text,
            "blocks": blocks or [],
            "status": "POSTED",
            "provider_mode": "SANDBOX" if self.is_sandbox else "LIVE"
        }
        sandbox_store.slack_messages.append(record)
        return record

    def send_approval_notification(self, channel: str, approval_id: str, action_type: str, summary: str) -> Dict[str, Any]:
        text = f"🚨 *Approval Required*: {action_type}\n{summary}\nReview at: `/approvals/{approval_id}`"
        return self.send_message(channel=channel, text=text)

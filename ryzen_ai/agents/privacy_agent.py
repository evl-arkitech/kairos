"""
Dedicated Privacy & Security Safeguard Subagent for AMD Ryzen AI A2A Ecosystem.
Sole purpose: Protect privacy, redact API keys, passwords, secrets, and proprietary code.
"""

import time
import logging
from typing import Any, Optional

from ryzen_ai.agents.base import BaseAgent
from ryzen_ai.a2a.protocol import A2AMessage, A2AResponse
from ryzen_ai.security.privacy_guard import PrivacyGuardEngine
from ryzen_ai.memory.memory_store import AgentMemoryStore

logger = logging.getLogger("ryzen_ai.agents.privacy")


class PrivacyAgent(BaseAgent):
    """
    Privacy & Security Guard Subagent.
    """

    def __init__(self, agent_id: str = "privacy_agent", bus=None, memory_store: Optional[AgentMemoryStore] = None):
        super().__init__(agent_id, bus, None, requested_tools=['code_ast_inspector_tool'])

    async def handle_message(self, message: A2AMessage) -> Any:
        start_time = time.time()
        logger.info(f"[{self.agent_id}] Received privacy/security task: '{message.action}' from {message.sender_id}")

        if message.action == "audit_privacy":
            text_content = message.payload.get("text", "")
            raw_text = message.payload.get("raw_text", text_content)
            
            # Check if payload was already redacted by BaseAgent wrapper
            was_pre_redacted = "[REDACTED_SECRET" in text_content or "[REDACTED_PROPRIETARY" in text_content
            
            redacted_text, detected_secrets = PrivacyGuardEngine.scan_and_redact(raw_text)
            is_clean = (len(detected_secrets) == 0) and not was_pre_redacted

            elapsed = time.time() - start_time
            return A2AResponse(
                task_id=message.task_id or message.message_id,
                status="SUCCESS",
                agent_id=self.agent_id,
                result={
                    "is_clean": is_clean,
                    "was_pre_redacted": was_pre_redacted,
                    "detected_secrets": detected_secrets,
                    "redacted_text": redacted_text
                },
                elapsed_sec=elapsed
            )

        elif message.action == "redact_payload":
            raw_payload = message.payload.get("data", {})
            sanitized_payload = PrivacyGuardEngine.sanitize_dict_payload(raw_payload)

            elapsed = time.time() - start_time
            return A2AResponse(
                task_id=message.task_id or message.message_id,
                status="SUCCESS",
                agent_id=self.agent_id,
                result={"sanitized_data": sanitized_payload},
                elapsed_sec=elapsed
            )

        return A2AResponse(
            task_id=message.task_id or message.message_id,
            status="FAILED",
            agent_id=self.agent_id,
            error_message=f"Unknown privacy action: {message.action}"
        )

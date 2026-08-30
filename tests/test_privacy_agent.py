"""
Unit Tests for Privacy Guard Engine and PrivacyAgent Subagent.
"""

import asyncio
from ryzen_ai.security.privacy_guard import PrivacyGuardEngine
from ryzen_ai.agents.privacy_agent import PrivacyAgent
from ryzen_ai.a2a.bus import A2ABus
from ryzen_ai.a2a.protocol import A2AMessage


def test_privacy_guard_secret_redaction():
    fake_gemini_key = "AIzaSyD1234567890123456789012345678901"
    raw_text = f"Connect to Gemini API using key {fake_gemini_key} for processing."

    redacted_text, detected = PrivacyGuardEngine.scan_and_redact(raw_text)

    assert "GOOGLE_GEMINI_API_KEY" in detected
    assert fake_gemini_key not in redacted_text
    assert "[REDACTED_SECRET:GOOGLE_GEMINI_API_KEY]" in redacted_text


def test_dict_payload_sanitization():
    raw_payload = {
        "user": "evlga",
        "api_key": "sk-proj-1234567890123456789012345678901234",
        "settings": {
            "token": "ghp_123456789012345678901234567890123456"
        }
    }

    sanitized = PrivacyGuardEngine.sanitize_dict_payload(raw_payload)

    assert sanitized["api_key"] == "[REDACTED_SECRET:API_KEY]"
    assert sanitized["settings"]["token"] == "[REDACTED_SECRET:TOKEN]"
    assert sanitized["user"] == "evlga"


def test_privacy_agent_bus_integration():
    bus = A2ABus()
    agent = PrivacyAgent("privacy_agent", bus)

    # Test audit_privacy Action over A2A bus
    msg = A2AMessage(
        sender_id="kairos",
        recipient_id="privacy_agent",
        action="audit_privacy",
        payload={"text": "Deploy model with AWS key AKIA1234567890123456"}
    )
    res = asyncio.run(bus.publish(msg))

    assert res.status == "SUCCESS"
    assert res.result["is_clean"] is False
    assert res.result["was_pre_redacted"] is True
    assert "AKIA1234567890123456" not in res.result["redacted_text"]

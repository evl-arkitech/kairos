"""
Unit Tests for A2A Bus and Message Protocol.
"""

import asyncio
from ryzen_ai.a2a.bus import A2ABus
from ryzen_ai.a2a.protocol import A2AMessage, A2AMessageType


def test_a2a_message_creation():
    msg = A2AMessage(
        sender_id="agent_alpha",
        recipient_id="agent_beta",
        message_type=A2AMessageType.TASK_REQUEST,
        action="test_action",
        payload={"key": "value"}
    )
    assert msg.sender_id == "agent_alpha"
    assert msg.recipient_id == "agent_beta"
    assert msg.action == "test_action"


def test_a2a_bus_registration():
    bus = A2ABus()
    received = []

    def dummy_handler(msg):
        received.append(msg)
        return "OK"

    bus.register_agent("test_agent", dummy_handler)
    
    msg = A2AMessage(sender_id="sender", recipient_id="test_agent", action="ping")
    res = asyncio.run(bus.publish(msg))
    
    assert res == "OK"
    assert len(received) == 1
    assert received[0].action == "ping"

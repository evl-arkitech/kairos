"""
Unit Tests for Dynamic Agent Discovery & Loader in AMD Ryzen AI Ecosystem.
"""

import sys
import tempfile
from pathlib import Path
import unittest

from ryzen_ai.a2a.bus import A2ABus
from ryzen_ai.a2a.protocol import A2AMessage, A2AResponse
from ryzen_ai.agents.base import BaseAgent
from ryzen_ai.agents.loader import AgentLoader, load_agents_from_directory, load_agent_from_file
from ryzen_ai.agents.orchestrator import KairosOrchestratorAgent


SAMPLE_AGENT_CODE = """
from ryzen_ai.agents.base import BaseAgent
from ryzen_ai.a2a.protocol import A2AMessage, A2AResponse

class CustomTestAgent(BaseAgent):
    AGENT_ID = "custom_dynamic_agent"

    async def handle_message(self, message: A2AMessage) -> A2AResponse:
        return A2AResponse(
            task_id=message.task_id or message.message_id,
            status="SUCCESS",
            agent_id=self.agent_id,
            result={"echo_action": message.action, "custom": True}
        )
"""


class TestAgentLoader(unittest.IsolatedAsyncioTestCase):
    """Test suite for dynamic agent discovery and instantiation."""

    def setUp(self):
        self.bus = A2ABus()

    def test_load_from_directory(self):
        with tempfile.TemporaryDirectory() as tmp_dir:
            agent_file = Path(tmp_dir) / "test_plugin_agent.py"
            agent_file.write_text(SAMPLE_AGENT_CODE, encoding="utf-8")

            agents = load_agents_from_directory(tmp_dir, bus=self.bus)
            self.assertIn("custom_dynamic_agent", agents)
            agent_inst = agents["custom_dynamic_agent"]
            self.assertIsInstance(agent_inst, BaseAgent)
            self.assertEqual(agent_inst.agent_id, "custom_dynamic_agent")

    def test_load_from_file(self):
        with tempfile.TemporaryDirectory() as tmp_dir:
            agent_file = Path(tmp_dir) / "single_agent.py"
            agent_file.write_text(SAMPLE_AGENT_CODE, encoding="utf-8")

            loaded = load_agent_from_file(agent_file, bus=self.bus)
            self.assertEqual(len(loaded), 1)
            self.assertEqual(loaded[0].agent_id, "custom_dynamic_agent")

    async def test_dynamic_agent_bus_dispatch(self):
        with tempfile.TemporaryDirectory() as tmp_dir:
            agent_file = Path(tmp_dir) / "dispatch_agent.py"
            agent_file.write_text(SAMPLE_AGENT_CODE, encoding="utf-8")

            agents = load_agents_from_directory(tmp_dir, bus=self.bus)
            agent_id = "custom_dynamic_agent"
            self.assertIn(agent_id, agents)

            msg = A2AMessage(
                sender_id="tester",
                recipient_id=agent_id,
                action="custom_ping",
                payload={"data": 123}
            )
            response = await self.bus.publish(msg)
            self.assertEqual(response.status, "SUCCESS")
            self.assertEqual(response.result.get("echo_action"), "custom_ping")
            self.assertTrue(response.result.get("custom"))

    def test_kairos_orchestrator_integration(self):
        with tempfile.TemporaryDirectory() as tmp_dir:
            agent_file = Path(tmp_dir) / "kairos_addon.py"
            agent_file.write_text(SAMPLE_AGENT_CODE, encoding="utf-8")

            kairos = KairosOrchestratorAgent("kairos_test_inst", self.bus)
            custom_agents = kairos.load_custom_agents_from_directory(tmp_dir)

            self.assertIn("custom_dynamic_agent", custom_agents)
            self.assertIn("custom_dynamic_agent", kairos.subagents)
            self.assertIn("custom_dynamic_agent", kairos.custom_agents)


if __name__ == "__main__":
    unittest.main()

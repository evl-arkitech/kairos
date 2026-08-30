"""
Unit Tests for BDR Cycle Engine & 4-Step Memory Persistence.
"""

import os
import asyncio
import tempfile
from ryzen_ai.memory.memory_store import AgentMemoryStore
from ryzen_ai.memory.bdr_engine import BDREngine
from ryzen_ai.a2a.bus import A2ABus
from ryzen_ai.a2a.protocol import A2AMessage
from ryzen_ai.agents.base import BaseAgent


class FaultyAgent(BaseAgent):
    """Test agent designed to throw an exception to test the 4-step problem resolution loop."""

    async def handle_message(self, message: A2AMessage):
        if message.action == "trigger_fault":
            raise ValueError("Simulated NPU Out-Of-Bounds Fault")
        return "OK"


def test_4step_memory_persistence():
    with tempfile.TemporaryDirectory() as tmp_dir:
        mem_file = os.path.join(tmp_dir, "test_memory.json")
        mem_store = AgentMemoryStore(memory_file=mem_file)

        bus = A2ABus()
        agent = FaultyAgent("faulty_agent", bus, memory_store=mem_store)

        msg = A2AMessage(sender_id="tester", recipient_id="faulty_agent", action="trigger_fault")
        res = asyncio.run(bus.publish(msg))

        assert res.status == "FAILED"
        assert "ValueError" in res.error_message
        assert len(mem_store.memories) >= 1

        # Verify recall
        recalled = mem_store.check_memory_before_execution("trigger_fault")
        assert recalled is not None
        assert recalled.error_type == "ValueError"


def test_bdr_engine_cycle():
    with tempfile.TemporaryDirectory() as tmp_dir:
        mem_file = os.path.join(tmp_dir, "bdr_memory.json")
        mem_store = AgentMemoryStore(memory_file=mem_file)
        bdr = BDREngine(memory_store=mem_store)

        report = asyncio.run(bdr.execute_bdr_cycle("NPU-Inference-Pipeline", "execute_npu_model"))

        assert report.build_status == "PASSED"
        assert report.is_hardened is True
        assert len(report.vulnerabilities_found) > 0
        assert len(report.refortification_patches) > 0

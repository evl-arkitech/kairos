"""
Unit Tests for Global Consciousness Pool and Collective Agent Memory Sharing.
"""

import asyncio
from ryzen_ai.consciousness.pool import GlobalConsciousnessPool
from ryzen_ai.a2a.bus import A2ABus
from ryzen_ai.a2a.protocol import A2AMessage
from ryzen_ai.agents.compute_agent import AMDComputeAgent
from ryzen_ai.agents.research_agent import ResearchAgent


def test_global_consciousness_deposit_and_recall():
    pool = GlobalConsciousnessPool()

    # Agent A deposits a discovery
    t1 = pool.deposit_thought(
        origin_agent_id="research_agent",
        topic="npu_optimization_latency",
        content="Direct DMA transfers reduce XDNA 2 latency by 45%",
        thought_type="DISCOVERY",
        importance_score=0.99
    )

    assert t1.thought_id in pool.thoughts

    # Agent B queries collective consciousness with thought_type filter
    recalled = pool.query_consciousness(
        query_text="Direct DMA transfers reduce XDNA 2 latency",
        thought_type="DISCOVERY",
        top_k=1
    )
    assert len(recalled) == 1
    assert recalled[0][0].origin_agent_id == "research_agent"
    assert "Direct DMA" in recalled[0][0].content


def test_cross_agent_consciousness_bus_flow():
    bus = A2ABus()
    research = ResearchAgent("research_agent", bus)
    compute = AMDComputeAgent("compute_agent", bus)

    # Compute agent runs action and deposits insight into global pool
    msg = A2AMessage(
        sender_id="kairos",
        recipient_id="compute_agent",
        action="execute_npu_model",
        payload={"model_name": "ResNet50"}
    )
    res = asyncio.run(bus.publish(msg))
    assert res.status == "SUCCESS"

    # Query pool to confirm consciousness deposit
    pool = GlobalConsciousnessPool()
    recent = pool.get_recent_consciousness_stream(limit=5)
    assert len(recent) > 0
    assert any(t.origin_agent_id == "compute_agent" for t in recent)

"""
Unit Tests for Creative Reasoning & Original Code Synthesis Engine.
"""

import asyncio
from ryzen_ai.reasoning.creative_reasoner import CreativeReasoningEngine, CreativeIdea
from ryzen_ai.a2a.bus import A2ABus
from ryzen_ai.a2a.protocol import A2AMessage
from ryzen_ai.agents.research_agent import ResearchAgent


def test_creative_engine_synthesis():
    engine = CreativeReasoningEngine()
    idea = engine.synthesize_original_solution(
        problem_statement="Accelerate ONNX Transformer model on AMD Ryzen AI NPU",
        reference_data=["Reference ONNX C++ API documentation", "Vitis AI Execution Provider manual"]
    )
    
    assert isinstance(idea, CreativeIdea)
    assert idea.novelty_score >= 0.90
    assert len(idea.synthesized_code_snippet) > 0
    assert "boilerplate" not in idea.synthesized_code_snippet.lower()


def test_research_agent_creative_synthesis():
    bus = A2ABus()
    agent = ResearchAgent("research_agent", bus)

    msg = A2AMessage(
        sender_id="tester",
        recipient_id="research_agent",
        action="research_topic",
        payload={"topic": "Zero-copy NPU Memory Streaming"}
    )
    res = asyncio.run(bus.publish(msg))

    assert res.status == "SUCCESS"
    assert "synthesized_code" in res.result
    assert res.result["novelty_score"] >= 0.90

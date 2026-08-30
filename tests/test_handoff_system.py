"""
Unit Tests for Agent-to-Agent (A2A) Handoff Coordination & Delegation Subsystem.
"""

import asyncio
from ryzen_ai.a2a.bus import A2ABus
from ryzen_ai.a2a.protocol import AgentHandoffEnvelope
from ryzen_ai.a2a.handoff import HandoffCoordinator
from ryzen_ai.agents.orchestrator import KairosOrchestratorAgent
from ryzen_ai.agents.precoding_agent import PreCodingAgent
from ryzen_ai.agents.game_agent import GameStudioAgent


def test_handoff_envelope_schema():
    envelope = AgentHandoffEnvelope(
        source_agent_id="kairos",
        target_agent_id="game_agent",
        action="synthesize_pbr_material",
        context_state={"theme": "INDUSTRIAL_METAL"},
        task_goal="The Warehouse Experiment 3D Pipeline",
        handoff_rationale="Delegate PBR shader synthesis to GameStudioAgent"
    )
    assert envelope.source_agent_id == "kairos"
    assert envelope.target_agent_id == "game_agent"
    assert envelope.action == "synthesize_pbr_material"
    assert envelope.handoff_rationale == "Delegate PBR shader synthesis to GameStudioAgent"
    assert envelope.timestamp > 0


def test_handoff_coordinator_execution():
    bus = A2ABus()
    coordinator = HandoffCoordinator()
    
    # Register receiving subagent
    precoding = PreCodingAgent("precoding_agent", bus)
    
    # Execute direct A2A Handoff
    res = asyncio.run(coordinator.execute_handoff(
        bus=bus,
        source_agent_id="kairos",
        target_agent_id="precoding_agent",
        action="research_pre_coding_standards",
        payload={"task_goal": "Build Cook-Torrance PBR Shaders for The Warehouse Experiment"},
        rationale="Delegate pre-coding 3D graphics research to PreCodingAgent",
        task_goal="The Warehouse Experiment 3D Graphics"
    ))

    assert res.status == "SUCCESS"
    assert res.agent_id == "precoding_agent"
    assert "golden_standards_applied" in res.result

    # Verify handoff audit history
    history = coordinator.get_recent_handoffs(limit=5)
    assert len(history) > 0
    latest_handoff = history[-1]
    assert latest_handoff.source_agent_id == "kairos"
    assert latest_handoff.target_agent_id == "precoding_agent"
    assert latest_handoff.action == "research_pre_coding_standards"


def test_base_agent_handoff_task_method():
    bus = A2ABus()
    orchestrator = KairosOrchestratorAgent("kairos", bus)
    game_agent = GameStudioAgent("game_agent", bus)

    # Test BaseAgent.handoff_task()
    res = asyncio.run(orchestrator.handoff_task(
        target_agent_id="game_agent",
        action="generate_project_art",
        payload={"target_game": "The Warehouse Experiment", "art_style": "DARK_NEBULA_PBR_HDR"},
        rationale="Hand off 4K PBR texture generation to GameStudioAgent"
    ))

    assert res.status == "SUCCESS"
    assert res.agent_id == "game_agent"
    assert res.result["status"] == "PROJECT_ART_GENERATED"
    assert res.result["graphics_standard"] == "AAA_COOK_TORRANCE_PBR"

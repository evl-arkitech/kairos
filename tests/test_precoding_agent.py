"""
Unit Tests for Modern Standards Engine and PreCodingAgent Subagent.
"""

import asyncio
from ryzen_ai.research.modern_standards import ModernStandardsEngine, PreCodingSpecification
from ryzen_ai.agents.precoding_agent import PreCodingAgent
from ryzen_ai.a2a.bus import A2ABus
from ryzen_ai.a2a.protocol import A2AMessage


def test_modern_standards_specification():
    spec = ModernStandardsEngine.research_and_specify("Build High Fidelity Dark Nebula Studio UI", "UI")
    assert isinstance(spec, PreCodingSpecification)
    assert len(spec.golden_standards_applied) > 0
    assert len(spec.banned_ai_cliches) > 0
    assert spec.ui_ux_fidelity_score >= 0.95


def test_precoding_scour_and_vectorize():
    res = ModernStandardsEngine.scour_and_vectorize_ui_knowledge()
    assert res["status"] == "SUCCESS"
    assert res["nodes_vectorized"] > 0
    assert res["styles_vectorized"] > 0
    assert res["abstract_code_samples_vectorized"] > 0


def test_precoding_agent_bus_integration():
    bus = A2ABus()
    agent = PreCodingAgent("precoding_agent", bus)

    # 1. Test research_pre_coding_standards Action
    msg = A2AMessage(
        sender_id="kairos",
        recipient_id="precoding_agent",
        action="research_pre_coding_standards",
        payload={"goal": "Develop zero-copy NPU DMA kernel"}
    )
    res = asyncio.run(bus.publish(msg))

    assert res.status == "SUCCESS"
    assert "golden_standards_applied" in res.result

    # 2. Test scour_and_vectorize_ui_knowledge Action over Bus
    scour_msg = A2AMessage(
        sender_id="kairos",
        recipient_id="precoding_agent",
        action="scour_and_vectorize_ui_knowledge",
        payload={}
    )
    scour_res = asyncio.run(bus.publish(scour_msg))

    assert scour_res.status == "SUCCESS"
    assert scour_res.result["nodes_vectorized"] > 0

    # 3. Test audit_code_fidelity Action with Banned Cliché Code
    cliche_code_msg = A2AMessage(
        sender_id="kairos",
        recipient_id="precoding_agent",
        action="audit_code_fidelity",
        payload={"code": "<table class='bootstrap-table'>Cyberpunk style</table>"}
    )
    audit_res = asyncio.run(bus.publish(cliche_code_msg))

    assert audit_res.status == "SUCCESS"
    assert audit_res.result["is_high_fidelity"] is False
    assert len(audit_res.result["cliches_detected"]) > 0


def test_warehouse_experiments_3d_graphics_specification():
    spec = ModernStandardsEngine.research_and_specify("Build AAA PBR Shaders & 3D Level Scenes for The Warehouse Experiment")
    assert isinstance(spec, PreCodingSpecification)
    assert any("Physically Based Rendering" in s for s in spec.golden_standards_applied)
    assert any("Texture Mapping" in s for s in spec.golden_standards_applied)
    assert any("ACES" in s for s in spec.golden_standards_applied)
    assert spec.ui_ux_fidelity_score >= 0.98

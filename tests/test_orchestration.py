"""
Integration Tests for Kairos Master Orchestrator and A2A Subagents.
"""

import asyncio
from ryzen_ai.a2a.bus import A2ABus
from ryzen_ai.agents.orchestrator import KairosOrchestratorAgent
from ryzen_ai.agents.strategist_agent import MasterStrategistAgent
from ryzen_ai.agents.game_agent import GameStudioAgent
from ryzen_ai.agents.precoding_agent import PreCodingAgent
from ryzen_ai.agents.privacy_agent import PrivacyAgent
from ryzen_ai.agents.package_agent import PackageAgent
from ryzen_ai.agents.algorithm_agent import AlgorithmAgent
from ryzen_ai.agents.research_agent import ResearchAgent
from ryzen_ai.agents.compute_agent import AMDComputeAgent
from ryzen_ai.agents.monitor_agent import MonitorAgent


def test_orchestration_workflow():
    bus = A2ABus()
    strategist = MasterStrategistAgent("strategist_agent", bus)
    game = GameStudioAgent("game_agent", bus)
    precoding = PreCodingAgent("precoding_agent", bus)
    privacy = PrivacyAgent("privacy_agent", bus)
    package = PackageAgent("package_agent", bus)
    algorithm = AlgorithmAgent("algorithm_agent", bus)
    compute = AMDComputeAgent("compute_agent", bus)
    research = ResearchAgent("research_agent", bus)
    monitor = MonitorAgent("monitor_agent", bus)
    kairos = KairosOrchestratorAgent("kairos", bus)

    result = asyncio.run(kairos.execute_task_pipeline("Deploy ONNX model to AMD NPU"))

    assert "task_id" in result
    assert result["orchestrator"] == "kairos"
    assert result["execution_status"] == "SUCCESS"
    assert "subagent_responses" in result
    
    responses = result["subagent_responses"]
    assert "master_strategy" in responses
    assert "game_studio" in responses
    assert "pre_coding_spec" in responses
    assert "privacy_audit" in responses
    assert "vector_graph" in responses
    assert "algorithm_update" in responses
    assert "research" in responses
    assert "compute_npu" in responses
    assert "monitor" in responses
    assert responses["compute_npu"]["npu_tops_utilized"] > 0
    assert responses["monitor"]["telemetry"]["npu_utilization_percent"] > 0


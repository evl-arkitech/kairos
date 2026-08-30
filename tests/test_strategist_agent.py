"""
Unit Tests for MasterStrategyEngine, MasterStrategistAgent Subagent, and MasterStrategistTool.
"""

from ryzen_ai.strategy.master_strategist import MasterStrategyEngine
from ryzen_ai.agents.strategist_agent import MasterStrategistAgent
from ryzen_ai.a2a.bus import A2ABus
from ryzen_ai.a2a.protocol import A2AMessage
from ryzen_ai.tools.registry import AgentToolRegistry


def test_master_strategy_engine():
    engine = MasterStrategyEngine()
    plan = engine.devise_strategy("Build Quantum Neural Pipeline")

    assert plan.target_goal == "Build Quantum Neural Pipeline"
    assert len(plan.optimized_execution_route) >= 4
    assert len(plan.advanced_execution_methods) >= 4
    assert len(plan.quantum_security_enhancements) >= 4
    assert plan.estimated_speedup_factor > 1.0


def test_strategist_agent_bus_integration():
    import asyncio
    async def _run():
        bus = A2ABus()
        agent = MasterStrategistAgent("strategist_agent", bus)

        # 1. Devise Strategy
        msg_strat = A2AMessage(
            sender_id="kairos",
            recipient_id="strategist_agent",
            action="devise_master_strategy",
            payload={"task_goal": "Optimize High-Fidelity Canvas UI"}
        )
        res_strat = await bus.publish(msg_strat)
        assert res_strat.status == "SUCCESS"
        assert res_strat.result["plan"]["estimated_speedup_factor"] >= 2.0

        # 2. Audit Security Posture
        msg_audit = A2AMessage(
            sender_id="kairos",
            recipient_id="strategist_agent",
            action="audit_security_posture",
            payload={}
        )
        res_audit = await bus.publish(msg_audit)
        assert res_audit.status == "SUCCESS"
        assert res_audit.result["quantum_resistant_key"] == "0xEVOLV3D"

    asyncio.run(_run())


def test_master_strategist_tool():
    registry = AgentToolRegistry()
    res = registry.execute_tool("master_strategist_tool", {"goal": "Test Strategic Tiling"})
    assert res.status == "SUCCESS"
    assert "plan" in res.output
    assert res.output["plan"]["security_rating"] == "QUANTUM_RESISTANT_MAX"

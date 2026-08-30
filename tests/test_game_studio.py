"""
Unit Tests for GameStudioEngine, GameStudioAgent Subagent, and GameStudioTool.
"""

from ryzen_ai.games.studio_engine import GameStudioEngine
from ryzen_ai.agents.game_agent import GameStudioAgent
from ryzen_ai.a2a.bus import A2ABus
from ryzen_ai.a2a.protocol import A2AMessage
from ryzen_ai.tools.registry import AgentToolRegistry


def test_game_studio_engine():
    engine = GameStudioEngine()
    
    # 1. PBR Material
    pbr = engine.synthesize_pbr_material("Corrugated_Steel_PBR", "INDUSTRIAL_METAL")
    assert pbr.material_name == "Corrugated_Steel_PBR"
    assert pbr.roughness == 0.25
    assert pbr.metallic == 0.90
    assert "Cook-Torrance" in pbr.shader_glsl_code
    assert "Albedo_2K.png" in pbr.albedo_map
    assert "Normal_2K.png" in pbr.normal_map
    assert "RMA_2K.png" in pbr.roughness_metallic_ao_map

    # 2. Game Mechanics
    mechanic = engine.generate_game_mechanic("WarehousePhysicsManipulator", "The Warehouse Experiments")
    assert mechanic.mechanic_name == "WarehousePhysicsManipulator"
    assert "WarehousePhysicsManipulator" in mechanic.implementation_code

    # 3. 3D Scene Building
    scene = engine.build_scene_environment("Warehouse_Sector_7", "The Warehouse Experiments")
    assert scene.scene_name == "Warehouse_Sector_7"
    assert scene.object_count > 100
    assert "Corrugated_Steel_PBR" in scene.pbr_materials_used


def test_game_studio_agent_bus_integration():
    import asyncio
    async def _run():
        bus = A2ABus()
        agent = GameStudioAgent("game_agent", bus)

        # Build Scene Environment Action
        msg = A2AMessage(
            sender_id="kairos",
            recipient_id="game_agent",
            action="build_scene_environment",
            payload={"scene_name": "Penthouse_Stealth", "target_game": "Mimik Zero Trust"}
        )
        res = await bus.publish(msg)
        assert res.status == "SUCCESS"
        assert res.result["scene"]["target_game"] == "Mimik Zero Trust"

    asyncio.run(_run())


def test_game_studio_tool():
    registry = AgentToolRegistry()
    res = registry.execute_tool("game_studio_tool", {
        "action": "pbr_material",
        "name": "Dark_Glass_PBR",
        "theme": "STEALTH_NEON"
    })
    assert res.status == "SUCCESS"
    assert res.output["pbr_material"]["material_name"] == "Dark_Glass_PBR"

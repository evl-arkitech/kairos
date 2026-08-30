"""
Unit Tests for Warehouse Experiments Game Update Module (Levels, Rigging, Narrative, Audio Replacement).
"""

from ryzen_ai.games.warehouse_experiments import WarehouseExperimentsStudio, WarehouseExperimentsUpdatePackage
from ryzen_ai.agents.game_agent import GameStudioAgent
from ryzen_ai.a2a.bus import A2ABus
from ryzen_ai.a2a.protocol import A2AMessage


def test_warehouse_experiments_studio_update():
    studio = WarehouseExperimentsStudio()
    pkg = studio.build_full_game_update()

    assert isinstance(pkg, WarehouseExperimentsUpdatePackage)
    assert pkg.game_title == "The Warehouse Experiments"
    assert len(pkg.levels) == 4
    assert pkg.levels[0].level_name == "Sub-Level 4 Loading Dock"
    assert pkg.levels[1].level_name == "Quantum Resonator Core"
    assert pkg.levels[2].level_name == "Sub-Zero Cryo Storage"
    assert pkg.levels[3].level_name == "Top Secret Assembly Line"

    # Player Rigging & Movement
    assert pkg.player_rig_movement.rig_type == "IK_HUMANOID_FULL_BODY"
    assert pkg.player_rig_movement.wall_run_enabled is True
    assert "WarehouseAdvancedPlayerController" in pkg.player_rig_movement.controller_code

    # Story Line
    assert pkg.story_line.protagonist == "Dr. Maya Vance (Lead Quantum Engineer)"
    assert len(pkg.story_line.chapters) == 4

    # Audio Script
    assert pkg.total_audio_lines >= 5
    assert pkg.audio_voice_script[0].speaker == "Dr. Maya Vance"


def test_game_agent_warehouse_update_bus_action():
    import asyncio
    async def _run():
        bus = A2ABus()
        agent = GameStudioAgent("game_agent", bus)

        msg = A2AMessage(
            sender_id="kairos",
            recipient_id="game_agent",
            action="update_warehouse_experiments",
            payload={}
        )
        res = await bus.publish(msg)
        assert res.status == "SUCCESS"
        assert res.result["update_package"]["game_title"] == "The Warehouse Experiments"
        assert len(res.result["update_package"]["levels"]) == 4

    asyncio.run(_run())

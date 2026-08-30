"""
Unit Tests for Godot-to-C++ Transpiler Engine and Godot File Wiping Framework.
"""

import os
from ryzen_ai.games.godot_to_cpp import GodotToCppTranspilerEngine
from ryzen_ai.agents.game_agent import GameStudioAgent
from ryzen_ai.a2a.bus import A2ABus
from ryzen_ai.a2a.protocol import A2AMessage


def test_godot_to_cpp_transpilation_and_wipe():
    transpiler = GodotToCppTranspilerEngine()

    # Test Transpilation
    result = transpiler.transpile_gdscript_to_cpp("extends Node3D\nfunc _process(delta): pass", "PlayerRigController")
    assert "class PlayerRigController" in result["hpp"]
    assert "Direct3D 12 / Vulkan Cook-Torrance Shader Pass" in result["cpp"]

    # Test Godot Wipe
    wipe_res = transpiler.wipe_all_godot_files()
    assert wipe_res["status"] == "GODOT_FILES_WIPED"
    assert os.path.exists(transpiler.cpp_dir)


def test_game_agent_godot_wipe_bus_action():
    import asyncio
    async def _run():
        bus = A2ABus()
        agent = GameStudioAgent("game_agent", bus)

        msg = A2AMessage(
            sender_id="kairos",
            recipient_id="game_agent",
            action="wipe_godot_and_transpile_to_cpp",
            payload={}
        )
        res = await bus.publish(msg)
        assert res.status == "SUCCESS"
        assert res.result["status"] == "GODOT_ABANDONED_AND_WIPED"

    asyncio.run(_run())

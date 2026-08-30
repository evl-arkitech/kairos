"""
Unit Tests for C++ Native Game MSVC Compilation & Executable Execution.
"""

import os
from cpp_engine.build_game import build_cpp_game
from ryzen_ai.agents.game_agent import GameStudioAgent
from ryzen_ai.a2a.bus import A2ABus
from ryzen_ai.a2a.protocol import A2AMessage


def test_cpp_game_build_script():
    build_res = build_cpp_game()
    assert build_res["status"] == "REAL_CPP_BUILD_SUCCESS"
    assert os.path.exists(build_res["binary"])
    assert build_res["binary_size_bytes"] > 100000


def test_game_agent_rebuild_cpp_bus_action():
    import asyncio
    async def _run():
        bus = A2ABus()
        agent = GameStudioAgent("game_agent", bus)

        msg = A2AMessage(
            sender_id="kairos",
            recipient_id="game_agent",
            action="rebuild_cpp_game",
            payload={}
        )
        res = await bus.publish(msg)
        assert res.status == "SUCCESS"
        assert res.result["status"] == "CPP_GAME_REBUILT"
        assert res.result["build_summary"]["status"] == "REAL_CPP_BUILD_SUCCESS"

    asyncio.run(_run())

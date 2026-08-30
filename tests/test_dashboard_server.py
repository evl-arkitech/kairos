"""
Unit Tests for Local Web UI Dashboard & Telemetry REST API.
"""

from ryzen_ai.dashboard.server import KairosDashboardHandler


def test_dashboard_handler_helpers():
    handler = KairosDashboardHandler.__new__(KairosDashboardHandler)

    # 1. System Status
    status = handler._get_system_status()
    assert "system_name" in status
    assert "npu_tops" in status
    assert status["execution_mode"] == "100% FULLY OFFLINE"

    # 2. Telemetry
    telem = handler._get_telemetry()
    assert "npu_utilization_pct" in telem
    assert "power_watts" in telem
    assert telem["max_tops"] >= 50.0

    # 3. Agents Info
    agents = handler._get_agents_info()
    assert len(agents["active_agents"]) == 9

    # 4. Game Info
    game = handler._get_game_info()
    assert game["title"] == "The Warehouse Experiments"
    assert len(game["levels"]) == 4

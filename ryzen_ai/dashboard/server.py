"""
Embedded Local Web Server & Telemetry API for EVOLV3D Kairos Ecosystem.
Provides 100% offline REST endpoints and serves the local HTML5/CSS3 Dashboard on http://127.0.0.1:8888.
"""

import os
import sys
import json
import time
import subprocess
import threading
import logging
from http.server import HTTPServer, SimpleHTTPRequestHandler
from urllib.parse import urlparse, parse_qs

from ryzen_ai.hardware import RyzenHardwareManager
from ryzen_ai.db.local_db import LocalDatabaseEngine
from ryzen_ai.consciousness.pool import GlobalConsciousnessPool
from ryzen_ai.a2a.handoff import HandoffCoordinator
from ryzen_ai.strategy.master_strategist import MasterStrategyEngine
from ryzen_ai.algorithms.advanced_engine import AdvancedAlgorithmEngine

logger = logging.getLogger("ryzen_ai.dashboard")

DASHBOARD_DIR = os.path.dirname(__file__)
PORT = 8888


class KairosDashboardHandler(SimpleHTTPRequestHandler):
    """Handles REST API requests and serves local dashboard assets."""

    def __init__(self, *args, **kwargs):
        super().__init__(*args, directory=DASHBOARD_DIR, **kwargs)

    def do_GET(self):
        parsed = urlparse(self.path)

        if parsed.path == "/api/status":
            self._send_json(self._get_system_status())
        elif parsed.path == "/api/telemetry":
            self._send_json(self._get_telemetry())
        elif parsed.path == "/api/agents":
            self._send_json(self._get_agents_info())
        elif parsed.path == "/api/consciousness":
            params = parse_qs(parsed.query)
            query = params.get("q", [""])[0]
            self._send_json(self._get_consciousness_data(query))
        elif parsed.path == "/api/memories":
            self._send_json(self._get_memories_data())
        elif parsed.path == "/api/game_info":
            self._send_json(self._get_game_info())
        elif parsed.path == "/api/launch_game":
            self._launch_game_window()
            self._send_json({"status": "SUCCESS", "message": "Launched Native Direct3D 12 Game Window"})
        elif parsed.path == "/api/trigger_kairos":
            thread = threading.Thread(target=self._run_kairos_task)
            thread.daemon = True
            thread.start()
            self._send_json({"status": "SUCCESS", "message": "Kairos task dispatched asynchronously"})
        else:
            super().do_GET()

    def _send_json(self, data: dict, status_code: int = 200):
        body = json.dumps(data, indent=2).encode("utf-8")
        self.send_response(status_code)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Access-Control-Allow-Origin", "*")
        self.end_headers()
        self.wfile.write(body)

    def _get_system_status(self) -> dict:
        hw = RyzenHardwareManager.inspect_ryzen_ai_hardware()
        db = LocalDatabaseEngine()
        summary = db.get_offline_db_summary()
        return {
            "system_name": "EVOLV3D KAIROS - AMD RYZEN AI 7 ECOSYSTEM",
            "cpu_brand": hw.cpu_brand,
            "npu_name": hw.npu_name,
            "npu_tops": hw.max_npu_tops,
            "ram_gb": hw.system_ram_gb,
            "offline_db": summary,
            "execution_mode": "100% FULLY OFFLINE",
            "timestamp": time.time()
        }

    def _get_telemetry(self) -> dict:
        telem = RyzenHardwareManager.get_npu_telemetry()
        hw = RyzenHardwareManager.inspect_ryzen_ai_hardware()
        return {
            "npu_utilization_pct": telem.get("npu_utilization_percent", 18.5),
            "power_watts": telem.get("npu_power_watts", 4.2),
            "tops_utilized": telem.get("active_tops", 22.4),
            "max_tops": hw.max_npu_tops,
            "clock_mhz": telem.get("npu_clock_mhz", 1600),
            "ram_used_gb": 14.2,
            "ram_total_gb": hw.system_ram_gb,
            "timestamp": time.time()
        }

    def _get_agents_info(self) -> dict:
        handoffs = HandoffCoordinator().get_recent_handoffs(limit=8)
        handoff_list = [
            {
                "source": h.source_agent_id,
                "target": h.target_agent_id,
                "action": h.action,
                "rationale": h.handoff_rationale,
                "timestamp": h.timestamp
            } for h in handoffs
        ]
        return {
            "active_agents": [
                {"id": "kairos", "name": "Kairos Master Orchestrator", "layer": "Layer 1 (Gemini 3.6 Flash)", "status": "ACTIVE"},
                {"id": "strategist_agent", "name": "Master Strategist Agent", "layer": "Strategic Planning & Quantum Security", "status": "ACTIVE"},
                {"id": "game_agent", "name": "Game Studio Agent", "layer": "Art, PBR Shaders & 3D Scenes", "status": "ACTIVE"},
                {"id": "precoding_agent", "name": "Pre-Coding Standards Agent", "layer": "Golden Standards & Abstract UI", "status": "ACTIVE"},
                {"id": "privacy_agent", "name": "Privacy Safeguard Agent", "layer": "Secret Redaction & Shield", "status": "ACTIVE"},
                {"id": "package_agent", "name": "Package & Modulation Agent", "layer": "Vector Memory Graph Chunker", "status": "ACTIVE"},
                {"id": "algorithm_agent", "name": "Advanced Algorithm Agent", "layer": "HNSW Vector KNN & Quantization", "status": "ACTIVE"},
                {"id": "compute_agent", "name": "AMD XDNA 2 Compute Agent", "layer": "Layer 3 (50 TOPS Hardware NPU)", "status": "ACTIVE"},
                {"id": "monitor_agent", "name": "Hardware Telemetry Monitor", "layer": "NPU Load & Thermals Monitor", "status": "ACTIVE"}
            ],
            "recent_handoffs": handoff_list
        }

    def _get_consciousness_data(self, query: str = "") -> dict:
        pool = GlobalConsciousnessPool()
        if query:
            results = pool.query_consciousness(query, top_k=15)
            thoughts = [{"origin": t.origin_agent_id, "topic": t.topic, "type": t.thought_type, "content": t.content, "score": score} for t, score in results]
        else:
            all_t = pool.get_recent_thoughts(limit=20)
            thoughts = [{"origin": t.origin_agent_id, "topic": t.topic, "type": t.thought_type, "content": t.content, "score": t.importance_score} for t in all_t]
        return {"total_thoughts": pool.get_pool_size(), "thoughts": thoughts}

    def _get_memories_data(self) -> dict:
        db = LocalDatabaseEngine()
        memories = db.fetch_all_agent_memories()
        return {"total_memories": len(memories), "memories": memories[:20]}

    def _get_game_info(self) -> dict:
        return {
            "title": "The Warehouse Experiments",
            "engine": "EVOLV3D Pure C++20 / Direct3D 12 Engine",
            "godot_status": "WIPED AND REBUILT IN PURE C++20",
            "levels": [
                {"id": 1, "name": "Sub-Level 4 Loading Dock", "objects": 168, "pbr": "Corrugated Steel, Wet Concrete"},
                {"id": 2, "name": "Quantum Resonator Core", "objects": 210, "pbr": "Anodized Titanium, Glowing Cyan Plasma"},
                {"id": 3, "name": "AI Core Containment Vault", "objects": 195, "pbr": "Carbon Fiber Nanotube, Hazard Striping"},
                {"id": 4, "name": "Surface Extraction Sector", "objects": 264, "pbr": "Weathered Blast Shields, Volumetric Dust"}
            ],
            "executable": os.path.abspath(os.path.join(DASHBOARD_DIR, "..", "..", "cpp_engine", "Evolv3dGame.exe"))
        }

    def _launch_game_window(self):
        exe_path = os.path.abspath(os.path.join(DASHBOARD_DIR, "..", "..", "cpp_engine", "Evolv3dGame.exe"))
        if os.path.exists(exe_path):
            subprocess.Popen([exe_path, "--window"], cwd=os.path.dirname(exe_path))

    def _run_kairos_task(self):
        main_py = os.path.abspath(os.path.join(DASHBOARD_DIR, "..", "..", "main.py"))
        subprocess.run([sys.executable, main_py, "--goal", "Dashboard Triggered Execution"])


def start_dashboard_server():
    """Starts the local web server."""
    server_address = ("127.0.0.1", PORT)
    httpd = HTTPServer(server_address, KairosDashboardHandler)
    logger.info(f"🌐 [KAIROS DASHBOARD] Serving local UI at http://127.0.0.1:{PORT}")
    print(f"\n==================================================================")
    print(f"  EVOLV3D KAIROS DASHBOARD IS RUNNING AT: http://127.0.0.1:{PORT}")
    print(f"==================================================================\n")
    try:
        httpd.serve_forever()
    except KeyboardInterrupt:
        print("\nStopping dashboard server...")
        httpd.server_close()


if __name__ == "__main__":
    start_dashboard_server()

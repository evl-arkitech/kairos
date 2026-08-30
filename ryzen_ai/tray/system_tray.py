"""
Windows System Tray Resident Worker for EVOLV3D Kairos Ecosystem.
Provides a background resident tray icon with autonomous 3-hour cron scheduler,
interactive context menu, and desktop notifications.
"""

import os
import sys
import time
import threading
import subprocess
import webbrowser
import logging
from datetime import datetime
from PIL import Image, ImageDraw, ImageFont

import pystray
from pystray import MenuItem as item

from ryzen_ai.cron.ecosystem_cron import EcosystemCronScheduler
from ryzen_ai.dashboard.server import PORT

logger = logging.getLogger("ryzen_ai.tray")
ROOT_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))


def create_tray_icon_image() -> Image.Image:
    """Generates a high-tech cyan/black EVOLV3D icon in PIL."""
    size = (64, 64)
    image = Image.new("RGBA", size, (0, 0, 0, 0))
    draw = ImageDraw.Draw(image)

    # Draw Outer Glowing Hexagon
    points = [(32, 4), (58, 18), (58, 46), (32, 60), (6, 46), (6, 18)]
    draw.polygon(points, fill=(10, 14, 20, 240), outline=(0, 240, 255, 255), width=3)

    # Draw Inner Glowing Glyph
    draw.line([(22, 20), (42, 20)], fill=(0, 240, 255, 255), width=3)
    draw.line([(22, 32), (36, 32)], fill=(57, 255, 20, 255), width=3)
    draw.line([(22, 44), (42, 44)], fill=(0, 240, 255, 255), width=3)
    draw.line([(22, 20), (22, 44)], fill=(0, 240, 255, 255), width=3)

    return image


class KairosSystemTrayApp:
    """Windows System Tray Resident Agent."""

    def __init__(self):
        self.scheduler = EcosystemCronScheduler()
        self.is_running = True
        self.icon = None
        self.cron_thread = None

    def start_cron_background_loop(self):
        """Background thread checking scheduled execution times."""
        while self.is_running:
            now = datetime.now()
            # 3am, 6am, 9am, 12pm, 3pm, 6pm, 9pm
            if now.hour in [3, 6, 9, 12, 15, 18, 21] and now.minute == 0:
                logger.info(f"[TRAY CRON] Autonomous scheduled trigger at {now.strftime('%I:%M %p')}")
                if self.icon:
                    self.icon.notify("Autonomous Game Update & Education Cron Started!", "EVOLV3D Kairos Engine")
                
                # Execute cron routine
                self.scheduler.execute_scheduled_job()

                if self.icon:
                    self.icon.notify("Autonomous Game Update & Lesson Generation Complete!", "EVOLV3D Kairos Engine")

                # Sleep 65s to avoid duplicate trigger in the same minute
                time.sleep(65)
            time.sleep(30)

    def trigger_kairos_action(self):
        """Dispatches Kairos execution pipeline."""
        if self.icon:
            self.icon.notify("Dispatched Kairos Multi-Agent Pipeline...", "EVOLV3D Kairos")
        main_py = os.path.join(ROOT_DIR, "main.py")
        subprocess.Popen([sys.executable, main_py], cwd=ROOT_DIR)

    def trigger_bdr_action(self):
        """Runs Build, Destroy, Refortify cycle."""
        if self.icon:
            self.icon.notify("Running BDR Hardening Chaos Test Cycle...", "EVOLV3D Kairos")
        main_py = os.path.join(ROOT_DIR, "main.py")
        subprocess.Popen([sys.executable, main_py, "--bdr"], cwd=ROOT_DIR)

    def launch_game_action(self):
        """Launches the C++20 Direct3D 12 3D Game Viewport."""
        exe_path = os.path.join(ROOT_DIR, "cpp_engine", "Evolv3dGame.exe")
        if os.path.exists(exe_path):
            if self.icon:
                self.icon.notify("Launching The Warehouse Experiments 3D Viewport...", "Direct3D 12 Engine")
            subprocess.Popen([exe_path, "--window"], cwd=os.path.dirname(exe_path))
        else:
            subprocess.run([sys.executable, os.path.join(ROOT_DIR, "cpp_engine", "build_game.py")], cwd=ROOT_DIR)
            subprocess.Popen([exe_path, "--window"], cwd=os.path.dirname(exe_path))

    def open_dashboard_action(self):
        """Opens live telemetry web dashboard."""
        webbrowser.open(f"http://127.0.0.1:{PORT}")

    def open_lessons_action(self):
        """Opens CRON_LESSONS folder in Windows Explorer."""
        lessons_dir = os.path.join(ROOT_DIR, "CRON_LESSONS")
        os.makedirs(lessons_dir, exist_ok=True)
        os.startfile(lessons_dir)

    def exit_action(self, icon, item):
        """Terminates tray worker."""
        self.is_running = False
        icon.stop()

    def run(self):
        """Starts system tray application."""
        self.cron_thread = threading.Thread(target=self.start_cron_background_loop)
        self.cron_thread.daemon = True
        self.cron_thread.start()

        # Start Dashboard Server in background thread if not already running
        def run_dashboard_bg():
            from ryzen_ai.dashboard.server import start_dashboard_server
            start_dashboard_server()

        dash_thread = threading.Thread(target=run_dashboard_bg)
        dash_thread.daemon = True
        dash_thread.start()

        menu = pystray.Menu(
            item("⚡ Run Kairos Multi-Agent Pipeline", lambda: self.trigger_kairos_action()),
            item("🛡️ Run BDR Hardening Cycle", lambda: self.trigger_bdr_action()),
            item("🎮 Launch The Warehouse Experiments (3D C++)", lambda: self.launch_game_action()),
            item("🌐 Open Live Telemetry Dashboard", lambda: self.open_dashboard_action()),
            item("📚 Open Educational Lessons Folder", lambda: self.open_lessons_action()),
            pystray.Menu.SEPARATOR,
            item("❌ Exit Kairos Resident Agent", self.exit_action)
        )

        self.icon = pystray.Icon(
            "EVOLV3D_Kairos_Agent",
            create_tray_icon_image(),
            "EVOLV3D Kairos - AMD Ryzen AI 7 (50 TOPS NPU)",
            menu
        )

        print("[TRAY AGENT] EVOLV3D Kairos System Tray Resident Agent Active.")
        self.icon.run()


if __name__ == "__main__":
    app = KairosSystemTrayApp()
    app.run()

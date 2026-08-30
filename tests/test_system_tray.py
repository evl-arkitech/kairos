"""
Unit Tests for Windows System Tray Resident Worker and Icon Generation.
"""

from PIL import Image
from ryzen_ai.tray.system_tray import create_tray_icon_image, KairosSystemTrayApp


def test_tray_icon_generation():
    img = create_tray_icon_image()
    assert isinstance(img, Image.Image)
    assert img.size == (64, 64)
    assert img.mode == "RGBA"


def test_system_tray_app_initialization():
    app = KairosSystemTrayApp()
    assert app.is_running is True
    assert app.scheduler is not None

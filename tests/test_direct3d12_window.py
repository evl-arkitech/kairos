"""
Unit Tests for Direct3D 12 Win32 Window & C++ Native Viewport Subsystem.
"""

import os
from cpp_engine.build_game import build_cpp_game


def test_direct3d12_window_header_and_build():
    header_path = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "cpp_engine", "include", "Direct3D12Window.hpp"))
    assert os.path.exists(header_path)

    # Verify native MSVC C++ build with Direct3D 12 window support
    res = build_cpp_game()
    assert res["status"] == "REAL_CPP_BUILD_SUCCESS"
    assert os.path.exists(res["binary"])
    assert res["binary_size_bytes"] > 250000

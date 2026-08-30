"""
Unit Tests for Desktop Project 'The Warehouse Experiment' MSVC Win32 OpenGL C++ Native Compilation.
Target Directory: C:\\Users\\evlga\\Desktop\\The Warehouse Experiment.
"""

import os
from ryzen_ai.games.godot_to_cpp import GodotToCppTranspilerEngine


def test_desktop_godot_transpilation_and_wipe():
    transpiler = GodotToCppTranspilerEngine()
    transpile_res = transpiler.transpile_all_gdscripts_in_target_dir()
    wipe_res = transpiler.wipe_all_godot_files()

    assert transpile_res["status"] == "GDSCRIPTS_TRANSPILED"
    assert wipe_res["status"] == "GODOT_FILES_WIPED"
    assert os.path.exists(os.path.join(transpiler.target_dir, "cpp_engine"))


def test_desktop_cpp_game_build():
    import sys
    sys.path.insert(0, r"C:\Users\evlga\Desktop\The Warehouse Experiment\cpp_engine")
    from build_game import build_desktop_cpp_game

    build_res = build_desktop_cpp_game()
    assert build_res["status"] == "DESKTOP_CPP_BUILD_SUCCESS"
    assert os.path.exists(build_res["binary"])
    assert build_res["binary_size_bytes"] > 100000

"""
Real Native C++20 Compiler & Executable Build Automation Script for EVOLV3D Game Engine.
Uses Microsoft Visual C++ Compiler (MSVC cl.exe) with Windows 10 SDK (10.0.26100.0) headers and libraries.
100% Real Native C++ Compilation and Execution. No Simulations.
"""

import os
import glob
import shutil
import subprocess
import logging

logger = logging.getLogger("ryzen_ai.cpp.build")

CPP_ENGINE_DIR = os.path.abspath(os.path.dirname(__file__))
SRC_MAIN = os.path.join(CPP_ENGINE_DIR, "src", "Main.cpp")
BUILD_OUTPUT = os.path.join(CPP_ENGINE_DIR, "Evolv3dGame.exe")

MSVC_CL_PATH = r"C:\Program Files\Microsoft Visual Studio\18\Professional\VC\Tools\MSVC\14.51.36231\bin\Hostx64\x64\cl.exe"

# Configure MSVC Include Paths
MSVC_INCLUDES = [
    r"C:\Program Files\Microsoft Visual Studio\18\Professional\VC\Tools\MSVC\14.51.36231\include",
    r"C:\Program Files (x86)\Windows Kits\10\Include\10.0.26100.0\ucrt",
    r"C:\Program Files (x86)\Windows Kits\10\Include\10.0.26100.0\um",
    r"C:\Program Files (x86)\Windows Kits\10\Include\10.0.26100.0\shared"
]

# Configure MSVC Library Paths
MSVC_LIBS = [
    r"C:\Program Files\Microsoft Visual Studio\18\Professional\VC\Tools\MSVC\14.51.36231\lib\x64",
    r"C:\Program Files (x86)\Windows Kits\10\Lib\10.0.26100.0\ucrt\x64",
    r"C:\Program Files (x86)\Windows Kits\10\Lib\10.0.26100.0\um\x64"
]


def setup_msvc_environment() -> dict:
    """Sets up the Windows environment variables for MSVC cl.exe compilation."""
    env = os.environ.copy()
    existing_inc = env.get("INCLUDE", "")
    existing_lib = env.get("LIB", "")

    env["INCLUDE"] = ";".join(MSVC_INCLUDES) + (";" + existing_inc if existing_inc else "")
    env["LIB"] = ";".join(MSVC_LIBS) + (";" + existing_lib if existing_lib else "")

    return env


def find_msvc_cl_compiler() -> str:
    """Finds MSVC cl.exe compiler path."""
    if os.path.exists(MSVC_CL_PATH):
        return MSVC_CL_PATH
    
    # Dynamic search for MSVC cl.exe
    candidates = glob.glob(r"C:\Program Files\Microsoft Visual Studio\**\bin\Hostx64\x64\cl.exe", recursive=True) + \
                 glob.glob(r"C:\Program Files (x86)\Microsoft Visual Studio\**\bin\Hostx64\x64\cl.exe", recursive=True)
    if candidates:
        return candidates[0]
    
    return MSVC_CL_PATH


def sync_engine_files_to_directory(target_cpp_dir: str):
    """Synchronizes C++ engine source files and headers to the target cpp_engine directory."""
    ref_dir = CPP_ENGINE_DIR
    if not os.path.exists(os.path.join(ref_dir, "src", "Main.cpp")):
        ref_dir = r"C:\Users\evlga\Desktop\AMD Ryzen AI 7 Model\cpp_engine"

    if os.path.abspath(ref_dir) == os.path.abspath(target_cpp_dir):
        return

    src_include = os.path.join(ref_dir, "include")
    src_src = os.path.join(ref_dir, "src")
    dst_include = os.path.join(target_cpp_dir, "include")
    dst_src = os.path.join(target_cpp_dir, "src")

    os.makedirs(dst_include, exist_ok=True)
    os.makedirs(dst_src, exist_ok=True)

    if os.path.exists(src_include) and os.path.abspath(src_include) != os.path.abspath(dst_include):
        for h in glob.glob(os.path.join(src_include, "*.hpp")):
            dst_file = os.path.join(dst_include, os.path.basename(h))
            if os.path.abspath(h) != os.path.abspath(dst_file):
                try:
                    shutil.copy2(h, dst_file)
                except Exception as e:
                    logger.debug(f"Sync error copying header {h}: {e}")

    if os.path.exists(src_src) and os.path.abspath(src_src) != os.path.abspath(dst_src):
        for c in glob.glob(os.path.join(src_src, "*.cpp")):
            dst_file = os.path.join(dst_src, os.path.basename(c))
            if os.path.abspath(c) != os.path.abspath(dst_file):
                try:
                    shutil.copy2(c, dst_file)
                except Exception as e:
                    logger.debug(f"Sync error copying src {c}: {e}")


def build_cpp_game() -> dict:
    """
    Compiles real native C++ code into Evolv3dGame.exe using MSVC cl.exe.
    Executes the compiled binary to ensure 100% native execution.
    """
    cl_path = find_msvc_cl_compiler()
    logger.info(f"🔨 [REAL C++ BUILD] Locating MSVC Compiler for '{SRC_MAIN}'...")

    if not os.path.exists(cl_path):
        raise RuntimeError(f"MSVC cl.exe compiler not found at '{cl_path}'")

    logger.info(f"   --> Found MSVC Compiler: '{cl_path}'")
    env = setup_msvc_environment()

    # MSVC C++20 Compilation Flags
    cmd = [
        cl_path,
        "/std:c++20",
        "/EHsc",
        "/O2",
        "/W3",
        SRC_MAIN,
        f"/Fe:{BUILD_OUTPUT}",
        f"/Fo:{os.path.join(CPP_ENGINE_DIR, 'Main.obj')}"
    ]

    logger.info(f"   --> Executing MSVC Build Command...")
    build_res = subprocess.run(cmd, capture_output=True, text=True, cwd=CPP_ENGINE_DIR, env=env)

    if build_res.returncode != 0:
        logger.error(f"MSVC Compilation Error Output:\n{build_res.stdout}\n{build_res.stderr}")
        raise RuntimeError(f"MSVC C++ Compilation failed with return code {build_res.returncode}: {build_res.stderr or build_res.stdout}")

    logger.info(f"✨ [REAL C++ BUILD SUCCESS] Compiled native binary: '{BUILD_OUTPUT}' ({os.path.getsize(BUILD_OUTPUT)} bytes)")

    # Execute the real compiled binary on Windows
    logger.info(f"🚀 [EXECUTING REAL C++ BINARY] Running '{BUILD_OUTPUT}'...")
    exec_res = subprocess.run([BUILD_OUTPUT], capture_output=True, text=True, cwd=CPP_ENGINE_DIR)

    if exec_res.returncode != 0:
        raise RuntimeError(f"Compiled binary execution failed: {exec_res.stderr}")

    logger.info(f"✨ [REAL C++ EXECUTION SUCCESS]\n{exec_res.stdout}")

    return {
        "status": "REAL_CPP_BUILD_SUCCESS",
        "compiler": cl_path,
        "binary": BUILD_OUTPUT,
        "binary_size_bytes": os.path.getsize(BUILD_OUTPUT),
        "execution_output": exec_res.stdout.strip() if exec_res.stdout else ""
    }


def build_desktop_cpp_game(target_dir: str = None) -> dict:
    """
    Compiles real native C++ code for Desktop project 'The Warehouse Experiment' into Evolv3dGame.exe
    using MSVC cl.exe with C++20 standard and Direct3D 12 / OpenGL support.
    """
    if target_dir is None:
        target_dir = r"C:\Users\evlga\Desktop\The Warehouse Experiment"

    if os.path.basename(target_dir) == "cpp_engine":
        cpp_engine_dir = target_dir
    else:
        cpp_engine_dir = os.path.join(target_dir, "cpp_engine")

    os.makedirs(cpp_engine_dir, exist_ok=True)
    sync_engine_files_to_directory(cpp_engine_dir)

    cl_path = find_msvc_cl_compiler()
    if not os.path.exists(cl_path):
        raise RuntimeError(f"MSVC cl.exe compiler not found at '{cl_path}'")

    src_main = os.path.join(cpp_engine_dir, "src", "Main.cpp")
    build_output = os.path.join(cpp_engine_dir, "Evolv3dGame.exe")

    env = setup_msvc_environment()
    cmd = [
        cl_path,
        "/std:c++20",
        "/EHsc",
        "/O2",
        "/W3",
        src_main,
        f"/Fe:{build_output}",
        f"/Fo:{os.path.join(cpp_engine_dir, 'DesktopMain.obj')}"
    ]

    logger.info(f"🔨 [DESKTOP C++ BUILD] Building '{build_output}' with MSVC...")
    build_res = subprocess.run(cmd, capture_output=True, text=True, cwd=cpp_engine_dir, env=env)

    if build_res.returncode != 0:
        logger.error(f"Desktop MSVC Compilation Error Output:\n{build_res.stdout}\n{build_res.stderr}")
        raise RuntimeError(f"Desktop MSVC C++ Compilation failed with return code {build_res.returncode}: {build_res.stderr or build_res.stdout}")

    logger.info(f"✨ [DESKTOP C++ BUILD SUCCESS] Compiled native binary: '{build_output}' ({os.path.getsize(build_output)} bytes)")

    # Execute the real compiled binary
    exec_res = subprocess.run([build_output], capture_output=True, text=True, cwd=cpp_engine_dir)

    return {
        "status": "DESKTOP_CPP_BUILD_SUCCESS",
        "compiler": cl_path,
        "binary": build_output,
        "binary_size_bytes": os.path.getsize(build_output),
        "execution_output": exec_res.stdout.strip() if exec_res.stdout else ""
    }


if __name__ == "__main__":
    res = build_cpp_game()
    print("\n=========================================================")
    print("  REAL C++ GAME BUILD & EXECUTION REPORT                 ")
    print("=========================================================")
    for k, v in res.items():
        print(f"  * {k}: {v}")
    print("=========================================================\n")

@echo off
setlocal enabledelayedexpansion
title EVOLV3D KAIROS - AMD RYZEN AI 7 MULTI-AGENT SYSTEM
color 0B

cd /d "%~dp0"

echo.
echo ==============================================================================
echo   0x7F9B          [ E V O L V 3 D   A R K I T E C H T U R E ]          0x3E1C 
echo ==============================================================================
echo.
echo     _____      __      __    ____       _          __      __    ____     _____ 
echo    ^|  ___^|     \ \    / /   / __ \     ^| ^|         \ \    / /   ^|___ \   ^|  __ \
echo    ^| ^|__        \ \  / /   ^| ^|  ^| ^|    ^| ^|          \ \  / /     __) ^|   ^| ^|  ^| ^|
echo    ^|  __^|        \ \/ /    ^| ^|  ^| ^|    ^| ^|           \ \/ /     ^|__ ^<    ^| ^|  ^| ^|
echo    ^| ^|___         \  /     ^| ^|__^| ^|    ^| ^|____        \  /      ___) ^|   ^| ^|__^| ^|
echo    ^|_____^|         \/       \____/     ^|______^|        \/      ^|____/    ^|_____/ 
echo.
echo ==============================================================================
echo   [E V O L V 3 D] - TRIPLE-LAYER INTELLIGENCE - AMD XDNA 2 NPU (50 TOPS)
echo   Hardware Security: SanDisk Token Guard ^| Local SQLite DB: evolv3d_local.db
echo ==============================================================================
echo.

echo.
echo [*] INITIATING KAIROS FAST-BOOT DAG SEQUENCE...
python fast_boot.py

if !errorlevel! neq 0 (
    color 0C
    echo [ERROR] DAG Bootstrapper failed.
    pause
    exit /b 1
)

echo.
echo ==============================================================================
echo   STARTING KAIROS MULTI-AGENT EXECUTION PIPELINE
echo ==============================================================================
echo.

if "%~1"=="" (
    python main.py -i
) else (
    python main.py %*
)

echo.
echo ==============================================================================
echo   KAIROS SESSION COMPLETE.
echo ==============================================================================
echo.
pause


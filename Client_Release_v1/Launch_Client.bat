@echo off
setlocal enabledelayedexpansion
title KAIROS CLIENT TERMINAL
color 0B

echo.
echo ==============================================================================
echo   0x7F9B          [ E V O L V 3 D   A R K I T E C H T U R E ]          0x3E1C 
echo ==============================================================================
echo   [KAIROS] - INITIALIZING CLIENT PRESENTATION VARIANT...
echo ==============================================================================
echo.

echo [*] Verifying UI dependencies...
python -c "import streamlit" >nul 2>&1
if !errorlevel! neq 0 (
    echo [*] Streamlit not found. Installing mass-production dependencies quietly...
    python -m pip install streamlit requests --quiet
)

echo [*] Dependencies verified.
echo [*] Engaging Local NPU Hooks and Edge Routing...
echo.
echo ==============================================================================
echo   LAUNCHING DASHBOARD IN BROWSER
echo ==============================================================================

python -m streamlit run app.py --server.headless false

pause

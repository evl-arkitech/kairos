@echo off
title EVOLV3D KAIROS - LIVE TELEMETRY DASHBOARD
color 0A

cd /d "C:\Users\evlga\Desktop\AMD Ryzen AI 7 Model"

echo.
echo ==============================================================================
echo   EVOLV3D KAIROS - LIVE TELEMETRY & CONTROL DASHBOARD
echo   Serving on: http://127.0.0.1:8888
echo ==============================================================================
echo.

start "" "http://127.0.0.1:8888"
python -m ryzen_ai.dashboard.server

pause

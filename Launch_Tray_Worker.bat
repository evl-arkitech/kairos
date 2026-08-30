@echo off
title EVOLV3D KAIROS - SYSTEM TRAY RESIDENT WORKER
color 09

cd /d "C:\Users\evlga\Desktop\AMD Ryzen AI 7 Model"

echo ==============================================================================
echo   EVOLV3D KAIROS - SYSTEM TRAY RESIDENT WORKER
echo   - Runs autonomous 3-hour cron scheduler in background
echo   - Host local telemetry server on http://127.0.0.1:8888
echo   - Right-click the cyan tray icon in notification area for quick actions
echo ==============================================================================

python -m ryzen_ai.tray.system_tray

pause

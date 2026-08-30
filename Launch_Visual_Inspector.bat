@echo off
title EVOLV3D KAIROS - MULTI-MODAL VISUAL PBR AUDIT
color 0E

cd /d "C:\Users\evlga\Desktop\AMD Ryzen AI 7 Model"

echo ==============================================================================
echo   EVOLV3D KAIROS - MULTI-MODAL VISUAL FRAME-BUFFER ^& PBR FIDELITY AUDIT
echo   - Inspects frame buffers for The Warehouse Experiments (Levels 1-4)
echo   - Audits Cook-Torrance Specular, ACES HDR exposure, and Normal maps
echo   - Stores AAA Graphics Certification records in evolv3d_local.db
echo ==============================================================================

python -m ryzen_ai.games.visual_inspector

pause

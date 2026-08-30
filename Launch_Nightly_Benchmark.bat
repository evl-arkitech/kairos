@echo off
title EVOLV3D KAIROS - NPU TOPS/WATT ENERGY PROFILER
color 0B

cd /d "C:\Users\evlga\Desktop\AMD Ryzen AI 7 Model"

echo ==============================================================================
echo   EVOLV3D KAIROS - HARDWARE ENERGY ^& NPU TOPS/WATT BENCHMARK
echo   - Profiles AMD XDNA 2 NPU (50 TOPS) TOPS/Watt efficiency ratio
echo   - Measures Layer 1, Layer 2, Layer 3, and D3D12 C++ engine frame latencies
echo   - Detects regressions and persists benchmark curve to evolv3d_local.db
echo ==============================================================================

python -m ryzen_ai.benchmarks.energy_profiler

pause

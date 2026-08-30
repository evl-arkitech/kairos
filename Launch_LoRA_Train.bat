@echo off
title EVOLV3D KAIROS - CONTINUOUS QWEN2.5-CODER LORA TRAINING
color 0D

cd /d "C:\Users\evlga\Desktop\AMD Ryzen AI 7 Model"

echo ==============================================================================
echo   EVOLV3D KAIROS - CONTINUOUS QWEN2.5-CODER LORA TRAINING PIPELINE
echo   - Extracts memories, resolutions, and consciousness from evolv3d_local.db
echo   - Trains custom Parameter-Efficient LoRA Adapters (r=16, alpha=32)
echo   - Exports adapter weights to evolv3d_qwen2.5_lora_adapters/
echo ==============================================================================

python -m ryzen_ai.training.lora_finetune %*

pause

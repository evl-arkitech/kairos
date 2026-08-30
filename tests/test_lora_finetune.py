"""
Unit Tests for Continuous Qwen2.5-Coder LoRA Fine-Tuning Pipeline.
"""

import os
from ryzen_ai.training.lora_finetune import LoRAFineTuningPipeline, LoRATrainingConfig


def test_lora_dataset_extraction_and_training():
    config = LoRATrainingConfig(num_epochs=1, r=8)
    pipeline = LoRAFineTuningPipeline(config=config)

    # 1. Test Dataset Extraction
    dataset_file = pipeline.extract_training_dataset_from_db()
    assert os.path.exists(dataset_file)
    assert os.path.getsize(dataset_file) > 0

    # 2. Test LoRA Cycle Execution
    res = pipeline.run_finetuning_cycle()
    assert res["status"] == "SUCCESS"
    assert os.path.exists(res["adapter_directory"])
    assert os.path.exists(os.path.join(res["adapter_directory"], "adapter_config.json"))
    assert os.path.exists(os.path.join(res["adapter_directory"], "evolv3d_adapter_info.json"))

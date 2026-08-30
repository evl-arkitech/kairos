"""
Unit Tests for Layer 2 Qwen2.5-Coder Offline Intelligence Engine.
"""

from ryzen_ai.reasoning.qwen_coder import Qwen25CoderLocalEngine, QwenCodeResult
from ryzen_ai.reasoning.creative_reasoner import CreativeReasoningEngine, CreativeIdea


def test_qwen_coder_initialization_and_synthesis():
    qwen = Qwen25CoderLocalEngine()
    assert qwen.model_name == "Qwen2.5-Coder-7B-Instruct"

    res = qwen.generate_code("Build Dark Nebula Obsidian UI with Canvas Starfield")
    assert isinstance(res, QwenCodeResult)
    assert res.model_name == "Qwen2.5-Coder-7B-Instruct"
    assert "initTwinklingStarsCanvas" in res.synthesized_code or "obsidian" in res.synthesized_code.lower()


def test_qwen_coder_kernel_synthesis():
    qwen = Qwen25CoderLocalEngine()
    res = qwen.generate_code("Synthesize zero-copy XDNA NPU kernel")
    assert isinstance(res, QwenCodeResult)
    assert "RyzenXDNA2KernelPipeline" in res.synthesized_code


def test_qwen_coder_model_discovery():
    qwen = Qwen25CoderLocalEngine()
    onnx_models = qwen.find_local_ryzen_ai_onnx_models()
    assert isinstance(onnx_models, list)

    active_ollama = qwen.get_active_ollama_model()
    # If Ollama daemon is running, it should find the local model (e.g. qwen2.5-coder:14b)
    if active_ollama is not None:
        assert "qwen" in active_ollama.lower()


def test_creative_reasoning_qwen_integration():
    engine = CreativeReasoningEngine()
    idea = engine.synthesize_original_solution("Build UI component", ["ref1", "ref2"])
    assert isinstance(idea, CreativeIdea)
    assert idea.novelty_score >= 0.95
    assert len(idea.synthesized_code_snippet) > 0

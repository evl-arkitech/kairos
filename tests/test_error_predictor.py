"""
Unit Tests for Predictive Error Model and Proactive Mitigation Engine.
"""

import asyncio
from ryzen_ai.reasoning.error_predictor import PredictiveErrorModel, ErrorPredictionRisk
from ryzen_ai.a2a.bus import A2ABus
from ryzen_ai.a2a.protocol import A2AMessage
from ryzen_ai.agents.compute_agent import AMDComputeAgent


def test_predictive_error_assessment():
    predictor = PredictiveErrorModel()
    
    # Test High Hazard Payload (Tensor Dim = 8192, Batch = 64)
    hazard, safe_payload = predictor.predict_and_prepare(
        action="execute_npu_model",
        payload={"tensor_dimension": 8192, "batch_size": 64}
    )

    assert isinstance(hazard, ErrorPredictionRisk)
    assert hazard.failure_probability >= 0.35
    assert hazard.predicted_failure_type == "NPU_VRAM_OVERFLOW"
    assert safe_payload["tile_size"] == 1024
    assert safe_payload["execution_provider"] == "DmlExecutionProvider"


def test_proactive_agent_premitigation():
    bus = A2ABus()
    agent = AMDComputeAgent("compute_agent", bus)

    # Send high hazard payload that triggers Predictive Error Pre-mitigation
    msg = A2AMessage(
        sender_id="kairos",
        recipient_id="compute_agent",
        action="execute_npu_model",
        payload={"tensor_dimension": 8192, "batch_size": 64}
    )
    res = asyncio.run(bus.publish(msg))

    assert res.status == "SUCCESS"
    assert res.result["npu_tops_utilized"] > 0

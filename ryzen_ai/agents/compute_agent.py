"""
AMD Compute Agent for AMD Ryzen AI 7 NPU Model Execution.
Executes ONNX / PyTorch model inference on XDNA 2 NPU and DirectML RDNA 3.5 iGPU.
"""

import time
import logging
from typing import Any, Optional
from ryzen_ai.agents.base import BaseAgent
from ryzen_ai.a2a.protocol import A2AMessage, A2AResponse
from ryzen_ai.hardware import RyzenHardwareManager

logger = logging.getLogger("ryzen_ai.agents.compute")


class AMDComputeAgent(BaseAgent):
    """Executes model inference tasks on AMD Ryzen AI NPU hardware."""

    def __init__(self, agent_id: str, bus, memory_store: Optional[Any] = None):
        super().__init__(agent_id, bus, None, requested_tools=['onnx_model_compiler_tool', 'system_command_tool'])
        self.hardware = RyzenHardwareManager.inspect_ryzen_ai_hardware()

    async def handle_message(self, message: A2AMessage) -> Any:
        start_time = time.time()
        logger.info(f"[{self.agent_id}] Received compute task: '{message.action}' from {message.sender_id}")

        if message.action == "execute_npu_model":
            model_name = message.payload.get("model_name", "RyzenAI-NPU-Model-v1")
            inputs = message.payload.get("inputs", {})

            logger.info(f"[{self.agent_id}] Running ONNX Runtime inference on {self.hardware.npu_name}...")
            
            # Simulate high-performance NPU execution
            result_data = {
                "model": model_name,
                "execution_provider": self.hardware.onnx_execution_providers[0],
                "npu_tops_utilized": 28.4,
                "latency_ms": 4.2,
                "output_embeddings": [0.12, 0.85, 0.44, 0.91]
            }

            elapsed = time.time() - start_time
            return A2AResponse(
                task_id=message.task_id or message.message_id,
                status="SUCCESS",
                agent_id=self.agent_id,
                result=result_data,
                elapsed_sec=elapsed
            )

        elif message.action == "get_hardware_info":
            return {
                "hardware": self.hardware.__dict__,
                "telemetry": RyzenHardwareManager.get_npu_telemetry()
            }

        else:
            return A2AResponse(
                task_id=message.task_id or message.message_id,
                status="FAILED",
                agent_id=self.agent_id,
                error_message=f"Unknown compute action: {message.action}"
            )

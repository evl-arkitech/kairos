"""
Configuration models for AMD Ryzen AI 7 Ecosystem & A2A Orchestration.
"""

from typing import Literal
from pydantic import BaseModel, Field


class HardwareConfig(BaseModel):
    """AMD Ryzen AI Hardware Accelerator Settings."""
    enable_npu: bool = Field(default=True, description="Enable XDNA 2 NPU Execution Provider")
    enable_gpu_directml: bool = Field(default=True, description="Enable RDNA 3.5 DirectML iGPU Acceleration")
    cpu_thread_limit: int = Field(default=8, ge=1, description="Max Zen 5 CPU worker threads")
    preferred_precision: Literal["int8", "fp16", "fp32", "bf16"] = Field(default="fp16")


class EcosystemConfig(BaseModel):
    """A2A Multi-Agent Orchestration Settings."""
    bus_type: Literal["async_event", "websocket"] = Field(default="async_event")
    max_concurrent_agents: int = Field(default=16, ge=1)
    agent_heartbeat_interval_sec: float = Field(default=1.0)
    hardware: HardwareConfig = Field(default_factory=HardwareConfig)

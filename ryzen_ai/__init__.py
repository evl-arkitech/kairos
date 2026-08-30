"""
AMD Ryzen AI 7 Model — Agent-to-Agent (A2A) Ecosystem & Kairos Master Orchestrator Engine.
"""

__version__ = "0.1.0"

from ryzen_ai.hardware import RyzenHardwareManager, HardwareInfo
from ryzen_ai.a2a.bus import A2ABus
from ryzen_ai.a2a.protocol import A2AMessage, A2AMessageType
from ryzen_ai.agents.orchestrator import KairosOrchestratorAgent

__all__ = [
    "RyzenHardwareManager",
    "HardwareInfo",
    "A2ABus",
    "A2AMessage",
    "A2AMessageType",
    "KairosOrchestratorAgent"
]

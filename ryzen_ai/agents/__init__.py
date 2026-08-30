"""
AMD Ryzen AI Agents Package.
Provides core subagents and dynamic agent discovery/loading utilities.
"""

from ryzen_ai.agents.base import BaseAgent
from ryzen_ai.agents.loader import AgentLoader, load_agents_from_directory, load_agent_from_file
from ryzen_ai.agents.orchestrator import KairosOrchestratorAgent
from ryzen_ai.agents.strategist_agent import MasterStrategistAgent
from ryzen_ai.agents.game_agent import GameStudioAgent
from ryzen_ai.agents.precoding_agent import PreCodingAgent
from ryzen_ai.agents.privacy_agent import PrivacyAgent
from ryzen_ai.agents.package_agent import PackageAgent
from ryzen_ai.agents.algorithm_agent import AlgorithmAgent
from ryzen_ai.agents.compute_agent import AMDComputeAgent
from ryzen_ai.agents.research_agent import ResearchAgent
from ryzen_ai.agents.monitor_agent import MonitorAgent

__all__ = [
    "BaseAgent",
    "AgentLoader",
    "load_agents_from_directory",
    "load_agent_from_file",
    "KairosOrchestratorAgent",
    "MasterStrategistAgent",
    "GameStudioAgent",
    "PreCodingAgent",
    "PrivacyAgent",
    "PackageAgent",
    "AlgorithmAgent",
    "AMDComputeAgent",
    "ResearchAgent",
    "MonitorAgent",
]

"""
Natural Language Intent Classifier & Task Router for AMD Ryzen AI Kairos Orchestrator.
Parses conversational user instructions and maps them to specialized subagents, tools, and workflows.
"""

import re
import time
import logging
from typing import Dict, Any, Optional, Tuple
from pydantic import BaseModel, Field

from ryzen_ai.tools.registry import AgentToolRegistry
from ryzen_ai.hardware import RyzenHardwareManager

logger = logging.getLogger("ryzen_ai.reasoning.nl_router")


class ParsedIntent(BaseModel):
    """Structured representation of a natural language user request."""
    intent_type: str  # CODE_GEN, GAME_STUDIO, BENCHMARK, TELEMETRY, BDR, AGENT_LOAD, TOOL_EXEC, GENERAL_PIPELINE
    primary_goal: str
    target_subagent: str
    action: str
    extracted_params: Dict[str, Any] = Field(default_factory=dict)
    confidence: float = 0.95
    natural_language_rationale: str = ""


class NaturalLanguageRouter:
    """
    Interprets natural language commands from CLI / Terminal and determines
    the optimal routing across the 9 Kairos subagents and 10 agent tools.
    """

    def __init__(self):
        self.tool_registry = AgentToolRegistry()

    def parse_instruction(self, user_text: str) -> ParsedIntent:
        """
        Analyzes a natural language prompt and extracts intent, parameters, and target subagent.
        """
        text = user_text.strip()
        lower = text.lower()

        # 0. Direct Conversational, Greeting & Dialogue Intent
        # Examples: "greetings Kairos", "hello", "who are you", "what can you do", "im excited to work with you", "thank you"
        is_greeting = any(lower.startswith(g) for g in ["greetings", "hello", "hi ", "hey ", "good morning", "good evening", "how are you", "who are you", "what can you do", "im excited", "i'm excited", "nice to meet"])
        is_conversational = any(c in lower for c in ["greetings kairos", "first time we interact", "excited to see what you can do", "thank you", "thanks kairos", "who are you"])
        if is_greeting or is_conversational:
            return ParsedIntent(
                intent_type="CONVERSATION",
                primary_goal=f"Direct erudite dialogue and conversational response to: '{text}'",
                target_subagent="kairos",
                action="converse",
                extracted_params={"user_text": text},
                confidence=0.99,
                natural_language_rationale="Routed to KAIROS Conversational Dialogue Engine for erudite pedagogical direct speech."
            )

        # 1. Erudite Teaching & Educational Masterclass Intent
        # Examples: "teach me about npu", "explain shaders", "how does hnsw work", "tell me about zero-copy", "curriculum"
        teach_match = re.search(r'(?:teach(?:\s+me)?|explain|how\s+does|what\s+is|break\s+down|tell\s+me\s+about|curriculum|masterclass|lesson)\s*(.*)', lower)
        if teach_match or any(k in lower for k in ["teach me", "explain ", "curriculum", "masterclass", "how it works", "learn about"]):
            topic = teach_match.group(1).strip() if teach_match and teach_match.group(1).strip() else text
            return ParsedIntent(
                intent_type="TEACH",
                primary_goal=f"Erudite pedagogical breakdown of: {topic or 'EVOLV3D Ecosystem'}",
                target_subagent="kairos",
                action="teach_concept",
                extracted_params={"topic": topic or text},
                confidence=0.99,
                natural_language_rationale=f"Routed to KAIROS Erudite Teacher for precise calculated architectural instruction on: '{topic}'"
            )


        # 1. Dynamic Agent Loading Intent
        load_match = re.search(r'(?:load|import)\s+(?:custom\s+)?agents?\s+(?:from\s+(?:directory\s+)?)?([^\s,;]+)', lower)
        if load_match or "load agent" in lower or "load agents" in lower:
            target_dir = load_match.group(1) if load_match else "./agents"
            # Strip trailing quotes or punctuation
            target_dir = target_dir.strip("'\"`.,;")
            return ParsedIntent(
                intent_type="AGENT_LOAD",
                primary_goal=f"Dynamically load custom agents from '{target_dir}'",
                target_subagent="kairos",
                action="load_custom_agents",
                extracted_params={"directory_path": target_dir},
                confidence=0.99,
                natural_language_rationale=f"Discovered dynamic agent discovery request for directory: {target_dir}"
            )

        # 2. Hardware Telemetry & System Status Intent
        # Examples: "check hardware status", "show npu utilization", "what are my TOPS", "telemetry", "npu power"
        if any(k in lower for k in ["hardware", "telemetry", "npu status", "system status", "utilization", "power", "tops", "sram", "xdna"]):
            return ParsedIntent(
                intent_type="TELEMETRY",
                primary_goal="Inspect AMD Ryzen AI 7 hardware, NPU utilization, and TOPS telemetry",
                target_subagent="monitor_agent",
                action="get_telemetry",
                extracted_params={"target": "AMD_RYZEN_AI_7_XDNA2"},
                confidence=0.98,
                natural_language_rationale="Routed to MonitorAgent for real-time AMD XDNA 2 hardware telemetry."
            )

        # 3. Game Studio, 3D Scenes, PBR Shaders, C++ Engine Intent
        # Examples: "build a warehouse scene", "make a 3d shader", "generate pbr materials", "create game mechanics", "compile c++ game"
        if any(k in lower for k in ["game", "scene", "shader", "pbr", "3d", "warehouse", "render", "texture", "mesh", "godot", "cpp engine", "mannequin"]):
            scene_name = "Warehouse_Sector_7"
            if "warehouse" in lower:
                scene_name = "The_Warehouse_Experiment_Alpha"
            return ParsedIntent(
                intent_type="GAME_STUDIO",
                primary_goal=text,
                target_subagent="game_agent",
                action="build_scene_environment",
                extracted_params={"scene_name": scene_name, "target_game": text, "graphics_tier": "AAA_PBR"},
                confidence=0.96,
                natural_language_rationale="Routed to GameStudioAgent for AAA PBR rendering, 3D scene creation, and C++ engine mechanics."
            )

        # 4. BDR Hardening Cycle Intent
        # Examples: "run bdr", "harden ecosystem", "simulate fault", "destroy and refortify"
        if any(k in lower for k in ["bdr", "harden", "hardening", "fault injection", "refortif"]):
            return ParsedIntent(
                intent_type="BDR",
                primary_goal="Execute Build-Destroy-Refortify hardening cycle",
                target_subagent="kairos",
                action="run_bdr_cycle",
                extracted_params={"target_component": "AMD-XDNA2-Pipeline"},
                confidence=0.99,
                natural_language_rationale="Routed to Kairos Orchestrator for proactive fault simulation and refortification."
            )

        # 5. Algorithm Optimization & Benchmarking Intent
        # Examples: "benchmark hnsw", "optimize algorithm", "test vector search speed", "quantize model"
        if any(k in lower for k in ["benchmark", "algorithm", "hnsw", "knn", "quantiz", "pagerank", "ops/sec", "latency test"]):
            return ParsedIntent(
                intent_type="BENCHMARK",
                primary_goal=text,
                target_subagent="algorithm_agent",
                action="update_algorithm",
                extracted_params={"algorithm_id": "hnsw_vector_knn", "task": text},
                confidence=0.95,
                natural_language_rationale="Routed to AlgorithmAgent to audit, benchmark, and optimize algorithmic throughput."
            )

        # 6. Privacy & Secret Sanitization Intent
        # Examples: "audit privacy", "check for secrets", "redact api keys", "scan passwords"
        if any(k in lower for k in ["privacy", "secret", "redact", "sanitize", "api key", "credentials"]):
            return ParsedIntent(
                intent_type="PRIVACY_AUDIT",
                primary_goal=text,
                target_subagent="privacy_agent",
                action="audit_privacy",
                extracted_params={"text": text},
                confidence=0.97,
                natural_language_rationale="Routed to PrivacyAgent for secret redaction and credential protection."
            )

        # 7. Code Synthesis & Kernel Generation Intent
        # Examples: "write a python script for...", "generate a zero-copy kernel", "synthesize code", "code me a..."
        if any(k in lower for k in ["code", "script", "kernel", "function", "synthesize", "write", "generate class", "implement"]):
            return ParsedIntent(
                intent_type="CODE_GEN",
                primary_goal=text,
                target_subagent="research_agent",
                action="research_topic",
                extracted_params={"topic": text, "reference_data": ["XDNA2 DMA", "Zero-Copy", "Qwen2.5-Coder"]},
                confidence=0.94,
                natural_language_rationale="Routed to ResearchAgent & Qwen2.5-Coder for offline non-boilerplate code synthesis."
            )

        # 8. General Goal Pipeline (Full Multi-Agent Orchestration)
        return ParsedIntent(
            intent_type="GENERAL_PIPELINE",
            primary_goal=text,
            target_subagent="kairos",
            action="execute_pipeline",
            extracted_params={"goal": text},
            confidence=0.92,
            natural_language_rationale="Dispatched to Kairos Master Orchestrator for full 9-agent ecosystem execution."
        )

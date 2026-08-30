"""
Research & Code Generation Agent for AMD Ryzen AI A2A Ecosystem.
Uses CreativeReasoningEngine to synthesize original, non-boilerplate code and solutions.
"""

import time
import logging
from typing import Any, Optional

from ryzen_ai.agents.base import BaseAgent
from ryzen_ai.a2a.protocol import A2AMessage, A2AResponse
from ryzen_ai.reasoning.creative_reasoner import CreativeReasoningEngine
from ryzen_ai.memory.memory_store import AgentMemoryStore

logger = logging.getLogger("ryzen_ai.agents.research")


class ResearchAgent(BaseAgent):
    """Executes creative research and original code synthesis tasks."""

    def __init__(self, agent_id: str, bus, memory_store: Optional[AgentMemoryStore] = None):
        super().__init__(agent_id, bus, None, requested_tools=['web_retrieval_tool'])
        self.creative_engine = CreativeReasoningEngine()

    async def handle_message(self, message: A2AMessage) -> Any:
        start_time = time.time()
        logger.info(f"[{self.agent_id}] Received research/code task: '{message.action}' from {message.sender_id}")

        if message.action in ["research_topic", "synthesize_code"]:
            topic = message.payload.get("topic", "AMD Ryzen AI 7 Architecture")
            reference_inputs = message.payload.get("references", [
                "AMD XDNA 2 NPU documentation",
                "DirectML iGPU execution provider specification",
                "Agent-to-Agent message passing patterns"
            ])

            logger.info(f"[{self.agent_id}] Synthesizing original non-boilerplate solution for '{topic}'...")
            
            # Synthesize custom original idea without boilerplate copy-pasting
            creative_idea = self.creative_engine.synthesize_original_solution(
                problem_statement=topic,
                reference_data=reference_inputs
            )

            result_data = {
                "topic": topic,
                "title": creative_idea.concept_title,
                "design_rationale": creative_idea.original_design_rationale,
                "synthesized_code": creative_idea.synthesized_code_snippet,
                "novelty_score": creative_idea.novelty_score,
                "speed_rating": creative_idea.execution_speed_rating
            }

            elapsed = time.time() - start_time
            return A2AResponse(
                task_id=message.task_id or message.message_id,
                status="SUCCESS",
                agent_id=self.agent_id,
                result=result_data,
                elapsed_sec=elapsed
            )

        return A2AResponse(
            task_id=message.task_id or message.message_id,
            status="FAILED",
            agent_id=self.agent_id,
            error_message=f"Unsupported research action: {message.action}"
        )

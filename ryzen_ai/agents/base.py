"""
Abstract Base Agent Definition for AMD Ryzen AI A2A Ecosystem.
Integrates Privacy Safeguards, Global Consciousness Pool, Predictive Error Prevention, 4-Step Problem Resolution, BDR Principles, and Agentic Tool Registry.
"""

from abc import ABC, abstractmethod
import traceback
import logging
from typing import Dict, Any, Optional
from ryzen_ai.a2a.protocol import A2AMessage, A2AResponse
from ryzen_ai.a2a.bus import A2ABus
from ryzen_ai.memory.memory_store import AgentMemoryStore
from ryzen_ai.reasoning.error_predictor import PredictiveErrorModel
from ryzen_ai.consciousness.pool import GlobalConsciousnessPool
from ryzen_ai.security.privacy_guard import PrivacyGuardEngine
from ryzen_ai.tools.registry import AgentToolRegistry
from ryzen_ai.tools.base_tool import ToolResult

logger = logging.getLogger("ryzen_ai.agents.base")


class BaseAgent(ABC):
    """
    Abstract Base Class for all Ecosystem Agents.
    Protected by PrivacyGuardEngine, connected to Global Consciousness Pool, and equipped with AgentToolRegistry.
    """

    def __init__(self, agent_id: str, bus: A2ABus, memory_store: Optional[AgentMemoryStore] = None, requested_tools: Optional[List[str]] = None):
        self.agent_id = agent_id
        self.bus = bus
        self.memory_store = memory_store or AgentMemoryStore()
        self.error_predictor = PredictiveErrorModel(self.memory_store)
        self.consciousness = GlobalConsciousnessPool()
        
        # Universal base tools given to every agent by default for memory and basic I/O
        base_tools = ["memory_access_tool", "local_file_io_tool", "system_command_tool"]
        final_tools = list(set(base_tools + (requested_tools or [])))
        self.tools = AgentToolRegistry(final_tools)
        
        self.bus.register_agent(self.agent_id, self.handle_message_wrapper)
        logger.info(f"Initialized Ecosystem Agent: '{self.agent_id}' equipped with {len(self.tools.list_tools())} targeted tools")

    def execute_agent_tool(self, tool_name: str, params: Dict[str, Any]) -> ToolResult:
        """Executes a tool from the AgentToolRegistry on behalf of the agent."""
        logger.info(f"[{self.agent_id}] Executing tool '{tool_name}'...")
        return self.tools.execute_tool(tool_name, params)

    async def handoff_task(
        self,
        target_agent_id: str,
        action: str,
        payload: Dict[str, Any],
        rationale: str = "",
        task_id: Optional[str] = None
    ) -> A2AResponse:
        """Formally delegates and hands off a task to a peer subagent."""
        from ryzen_ai.a2a.handoff import HandoffCoordinator
        return await HandoffCoordinator().execute_handoff(
            bus=self.bus,
            source_agent_id=self.agent_id,
            target_agent_id=target_agent_id,
            action=action,
            payload=payload,
            rationale=rationale,
            task_id=task_id
        )

    async def handle_message_wrapper(self, message: A2AMessage) -> Any:
        """
        Wraps message handling with:
        1. PRIVACY & SECRET SANITIZATION: Redacts API keys, secrets, & passwords from incoming payload
        2. GLOBAL CONSCIOUSNESS SEARCH: Checks collective thoughts from peer agents
        3. PREDICTIVE ERROR MODEL: Pre-calculates failure probability & pre-applies mitigations
        4. ACTION EXECUTION: Runs agent logic
        5. PRIVACY-CHECKED CONSCIOUSNESS DEPOSIT: Redacts & stores insight into Global Consciousness Pool
        6. 4-STEP PROBLEM RESOLUTION LOOP: Identify -> Log -> Solve -> Commit to Memory on error
        """
        # 1. Privacy Safeguard Audit & Payload Redaction
        message.payload = PrivacyGuardEngine.sanitize_dict_payload(message.payload)

        # 2. Check Global Consciousness for shared insights from peer agents
        shared_thoughts = self.consciousness.query_consciousness(message.action, top_k=2)
        if shared_thoughts:
            top_thought = shared_thoughts[0][0]
            logger.info(f"[{self.agent_id}] Consciousness Recall from '{top_thought.origin_agent_id}': {top_thought.content[:80]}...")

        # 3. Run Predictive Error Hazard Assessment BEFORE execution
        hazard_report, safe_payload = self.error_predictor.predict_and_prepare(
            action=message.action,
            payload=message.payload,
            sender_id=message.sender_id
        )

        if hazard_report.failure_probability >= 0.30:
            logger.info(
                f"[{self.agent_id}] Pre-emptively prepared agent with mitigation strategy: "
                f"{hazard_report.proactive_mitigation_strategy}"
            )
            # Deposit privacy-sanitized hazard observation into Global Consciousness
            clean_hazard_content, _ = PrivacyGuardEngine.scan_and_redact(
                f"Pre-mitigated hazard: {hazard_report.predicted_failure_type} via {hazard_report.proactive_mitigation_strategy}"
            )
            self.consciousness.deposit_thought(
                origin_agent_id=self.agent_id,
                topic=message.action,
                content=clean_hazard_content,
                thought_type="PREDICTED_HAZARD",
                importance_score=0.9
            )
            message.payload = safe_payload

        # 4. Execute Action Handler
        try:
            response = await self.handle_message(message)
            
            # 5. Deposit Privacy-Sanitized Insight into Global Consciousness Pool
            if isinstance(response, A2AResponse) and response.status == "SUCCESS":
                clean_content, _ = PrivacyGuardEngine.scan_and_redact(f"Successfully executed action '{message.action}'")
                self.consciousness.deposit_thought(
                    origin_agent_id=self.agent_id,
                    topic=message.action,
                    content=clean_content,
                    thought_type="OBSERVATION",
                    importance_score=0.75
                )
            return response

        except Exception as e:
            # 6. HANDOFF TO ISOLATED INVESTIGATOR AGENT (Sovereign Self-Healing)
            tb_str = traceback.format_exc()
            logger.error(f"[{self.agent_id}] Exception during '{message.action}'. Handoff to InvestigatorAgent. Error: {str(e)}")

            if self.bus and self.agent_id != "investigator_agent":
                # Asynchronously dispatch sovereign investigation (Fire and Forget)
                import asyncio
                inv_msg = A2AMessage(
                    sender_id=self.agent_id,
                    target_id="investigator_agent",
                    action="analyze_and_hotfix",
                    payload={
                        "failing_action": message.action,
                        "error": str(e),
                        "traceback": tb_str
                    }
                )
                asyncio.create_task(self.bus.publish(inv_msg))

            return A2AResponse(
                task_id=message.task_id or message.message_id,
                status="FAILED",
                agent_id=self.agent_id,
                error_message=f"[{type(e).__name__}] {str(e)}",
                result={
                    "status": "AWAITING_SOVEREIGN_INVESTIGATION",
                    "action_required": "Dispatch to InvestigatorAgent",
                    "payload": {
                        "failing_action": message.action,
                        "error": str(e),
                        "traceback": tb_str
                    }
                }
            )

    @abstractmethod
    async def handle_message(self, message: A2AMessage) -> Any:
        """Processes incoming A2AMessages from the bus."""
        pass

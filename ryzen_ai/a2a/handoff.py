"""
Agent-to-Agent (A2A) Handoff Coordination, Multi-Hop Delegation & Observable Waterfall.
Manages structured handoffs, delegation chains, state propagation, and audit trails.
"""

import time
import logging
from typing import Dict, Any, List, Optional

from ryzen_ai.a2a.protocol import (
    A2AMessage, A2AMessageType, A2AMessagePriority,
    A2AResponse, AgentHandoffEnvelope
)
from ryzen_ai.a2a.bus import A2ABus
from ryzen_ai.consciousness.pool import GlobalConsciousnessPool
from ryzen_ai.db.local_db import LocalDatabaseEngine

logger = logging.getLogger("ryzen_ai.a2a.handoff")


class HandoffCoordinator:
    """
    Coordinates structured agent-to-agent task handoffs, multi-hop delegation chains,
    and observable state propagation across the ecosystem.
    """

    _instance = None

    def __new__(cls):
        if cls._instance is None:
            cls._instance = super(HandoffCoordinator, cls).__new__(cls)
            cls._instance.handoff_history = []
            cls._instance.consciousness = GlobalConsciousnessPool()
            cls._instance.db = LocalDatabaseEngine()
            cls._instance.active_delegation_chains: Dict[str, List[str]] = {}
            logger.info("🤝 [A2A HANDOFF COORDINATOR] Initialized structured subagent handoff subsystem.")
        return cls._instance

    async def execute_handoff(
        self,
        bus: A2ABus,
        source_agent_id: str,
        target_agent_id: str,
        action: str,
        payload: Dict[str, Any],
        rationale: str = "",
        task_goal: str = "",
        task_id: Optional[str] = None,
        priority: A2AMessagePriority = A2AMessagePriority.HIGH,
        delegation_chain: Optional[List[str]] = None
    ) -> A2AResponse:
        """Executes a formal agent handoff with delegation chain tracking."""
        chain = list(delegation_chain or [])
        if source_agent_id not in chain:
            chain.append(source_agent_id)

        handoff_envelope = AgentHandoffEnvelope(
            source_agent_id=source_agent_id,
            target_agent_id=target_agent_id,
            action=action,
            context_state=payload,
            task_goal=task_goal,
            handoff_rationale=rationale,
            delegation_chain=chain,
            timestamp=time.time()
        )

        self.handoff_history.append(handoff_envelope)

        # Track active delegation chain
        chain_id = task_id or handoff_envelope.handoff_id
        self.active_delegation_chains[chain_id] = chain + [target_agent_id]

        logger.info(
            f"🤝 [A2A HANDOFF] '{source_agent_id}' -> '{target_agent_id}' | "
            f"Action: '{action}' | Priority: {priority.value} | "
            f"Chain: {' -> '.join(chain + [target_agent_id])} | "
            f"Rationale: '{rationale or 'Autonomous pipeline step'}'"
        )

        # Deposit handoff milestone into Global Consciousness
        self.consciousness.deposit_thought(
            origin_agent_id=source_agent_id,
            topic=f"HANDOFF_{action}",
            content=f"Handed off '{action}' to '{target_agent_id}': {rationale}",
            thought_type="OBSERVATION",
            importance_score=0.80
        )

        # Construct formal A2AMessage with HANDOFF envelope and delegation chain
        message = A2AMessage(
            sender_id=source_agent_id,
            recipient_id=target_agent_id,
            message_type=A2AMessageType.HANDOFF,
            priority=priority,
            task_id=task_id,
            action=action,
            payload=payload,
            handoff=handoff_envelope,
            delegation_chain=chain + [target_agent_id]
        )

        response = await bus.publish(message)
        if isinstance(response, A2AResponse):
            response.delegation_chain = chain + [target_agent_id]
            return response
        elif isinstance(response, dict):
            return A2AResponse(
                task_id=task_id or message.message_id,
                status="SUCCESS",
                agent_id=target_agent_id,
                result=response,
                delegation_chain=chain + [target_agent_id]
            )
        else:
            return A2AResponse(
                task_id=task_id or message.message_id,
                status="SUCCESS",
                agent_id=target_agent_id,
                result={"data": response},
                delegation_chain=chain + [target_agent_id]
            )

    async def execute_multi_hop(
        self,
        bus: A2ABus,
        hops: List[Dict[str, Any]],
        task_id: Optional[str] = None,
        task_goal: str = ""
    ) -> List[A2AResponse]:
        """
        Executes a multi-hop delegation chain: Agent A -> Agent B -> Agent C.
        Each hop receives the accumulated context from previous hops.
        """
        responses = []
        accumulated_context = {}
        chain = []

        for hop in hops:
            source = hop.get("source", chain[-1] if chain else "kairos")
            target = hop["target"]
            action = hop["action"]
            payload = {**accumulated_context, **hop.get("payload", {})}
            rationale = hop.get("rationale", f"Multi-hop delegation step to {target}")

            resp = await self.execute_handoff(
                bus=bus,
                source_agent_id=source,
                target_agent_id=target,
                action=action,
                payload=payload,
                rationale=rationale,
                task_goal=task_goal,
                task_id=task_id,
                delegation_chain=chain
            )
            responses.append(resp)
            chain.append(target)

            # Accumulate context for next hop
            if isinstance(resp, A2AResponse) and resp.status == "SUCCESS":
                accumulated_context.update(resp.result)

        return responses

    def get_recent_handoffs(self, limit: int = 10) -> List[AgentHandoffEnvelope]:
        return self.handoff_history[-limit:]

    def get_delegation_chain(self, task_id: str) -> List[str]:
        return self.active_delegation_chains.get(task_id, [])

"""
Async Agent-to-Agent (A2A) Event Bus, Message Router & Observable Communication Waterfall.
Enables high-throughput inter-agent messaging with priority routing, concurrent fan-out dispatch,
capability-based discovery, agent status tracking, and observable handoff waterfall telemetry.
"""

import asyncio
import time
import logging
from typing import Dict, Any, Callable, List, Optional, Tuple
from ryzen_ai.a2a.protocol import (
    A2AMessage, A2AMessageType, A2AMessagePriority,
    A2AResponse, AgentCapabilityCard, AgentStatus, AgentStateRecord
)

logger = logging.getLogger("ryzen_ai.a2a.bus")


class WaterfallEntry:
    """Single observable entry in the A2A communication waterfall timeline."""
    __slots__ = ('timestamp', 'source', 'target', 'action', 'priority',
                 'message_type', 'latency_ms', 'status', 'delegation_chain')

    def __init__(self, source: str, target: str, action: str, priority: str,
                 message_type: str, latency_ms: float = 0.0, status: str = "DISPATCHED",
                 delegation_chain: Optional[List[str]] = None):
        self.timestamp = time.time()
        self.source = source
        self.target = target
        self.action = action
        self.priority = priority
        self.message_type = message_type
        self.latency_ms = latency_ms
        self.status = status
        self.delegation_chain = delegation_chain or []

    def to_dict(self) -> Dict[str, Any]:
        return {
            "timestamp": self.timestamp, "source": self.source, "target": self.target,
            "action": self.action, "priority": self.priority, "message_type": self.message_type,
            "latency_ms": round(self.latency_ms, 3), "status": self.status,
            "delegation_chain": self.delegation_chain
        }


class A2ABus:
    """Central Event Bus for A2A Ecosystem agent messaging with observable waterfall."""

    def __init__(self, enable_zmq_bridge: bool = True):
        self._listeners: Dict[str, List[Callable[[A2AMessage], Any]]] = {}
        self._agent_handlers: Dict[str, Callable[[A2AMessage], Any]] = {}
        self._agent_capabilities: Dict[str, AgentCapabilityCard] = {}
        self._agent_state: Dict[str, AgentStateRecord] = {}
        self._history: List[A2AMessage] = []
        self._waterfall: List[WaterfallEntry] = []
        self._pending_replies: Dict[str, asyncio.Future] = {}
        
        self.zmq_bridge = None
        if enable_zmq_bridge:
            try:
                from ryzen_ai.a2a.zmq_bridge import ZmqBridge
                self.zmq_bridge = ZmqBridge(bus=self)
                self.zmq_bridge.start()
            except Exception as e:
                logger.error(f"Failed to start ZMQ Bridge: {e}")

    def register_agent(self, agent_id: str, handler: Callable[[A2AMessage], Any],
                       capability_card: Optional[AgentCapabilityCard] = None) -> None:
        """Registers a specialized agent, its message handler, and optional capability card."""
        self._agent_handlers[agent_id] = handler
        self._agent_state[agent_id] = AgentStateRecord(agent_id=agent_id)
        if capability_card:
            self._agent_capabilities[agent_id] = capability_card
        logger.info(f"Registered A2A Agent on bus: '{agent_id}'")

    def unregister_agent(self, agent_id: str) -> None:
        self._agent_handlers.pop(agent_id, None)
        self._agent_state.pop(agent_id, None)
        self._agent_capabilities.pop(agent_id, None)
        logger.info(f"Unregistered A2A Agent: '{agent_id}'")

    def get_agent_status(self, agent_id: str) -> AgentStatus:
        state = self._agent_state.get(agent_id)
        return state.status if state else AgentStatus.OFFLINE

    def set_agent_status(self, agent_id: str, status: AgentStatus, action: Optional[str] = None, task_id: Optional[str] = None) -> None:
        if agent_id in self._agent_state:
            state = self._agent_state[agent_id]
            state.status = status
            state.current_action = action
            state.active_task_id = task_id
            state.last_state_change = time.time()

    def get_all_agent_statuses(self) -> Dict[str, Any]:
        return {aid: state.model_dump() for aid, state in self._agent_state.items()}

    def get_agent_capability(self, agent_id: str) -> Optional[AgentCapabilityCard]:
        return self._agent_capabilities.get(agent_id)

    def discover_agents_for_action(self, action: str) -> List[str]:
        """Capability-based agent discovery: finds agents that support a given action."""
        matches = []
        for agent_id, card in self._agent_capabilities.items():
            if action in card.supported_actions:
                matches.append(agent_id)
        return matches

    def subscribe(self, action: str, callback: Callable[[A2AMessage], Any]) -> None:
        if action not in self._listeners:
            self._listeners[action] = []
        self._listeners[action].append(callback)

    async def _invoke_handler(self, agent_id: str, message: A2AMessage) -> Any:
        """Invokes an agent handler with deep state tracking and latency measurement."""
        handler = self._agent_handlers[agent_id]
        
        # Determine deep state based on target action
        target_status = AgentStatus.BUSY
        if message.action in ["execute_npu_model", "update_algorithm"]:
            target_status = AgentStatus.HARDWARE_EXECUTION
        elif message.action in ["synthesize_code", "research_topic"]:
            target_status = AgentStatus.SYNTHESIZING_CODE
            
        self.set_agent_status(agent_id, target_status, action=message.action, task_id=message.task_id)
        
        start_t = time.time()
        try:
            if asyncio.iscoroutinefunction(handler):
                result = await handler(message)
            else:
                result = await asyncio.to_thread(handler, message)
                
            latency_ms = (time.time() - start_t) * 1000.0
            
            # Update Deep State Tracker
            state = self._agent_state[agent_id]
            state.tasks_completed += 1
            state.total_compute_time += (time.time() - start_t)
            
            self.set_agent_status(agent_id, AgentStatus.IDLE)

            # Record waterfall entry
            self._waterfall.append(WaterfallEntry(
                source=message.sender_id, target=agent_id, action=message.action,
                priority=message.priority.value, message_type=message.message_type.value,
                latency_ms=latency_ms, status="SUCCESS",
                delegation_chain=list(message.delegation_chain)
            ))
            return result
        except Exception as e:
            latency_ms = (time.time() - start_t) * 1000.0
            self.set_agent_status(agent_id, AgentStatus.ERROR)
            
            self._waterfall.append(WaterfallEntry(
                source=message.sender_id, target=agent_id, action=message.action,
                priority=message.priority.value, message_type=message.message_type.value,
                latency_ms=latency_ms, status=f"ERROR: {type(e).__name__}",
                delegation_chain=list(message.delegation_chain)
            ))
            raise

    async def publish(self, message: A2AMessage) -> Optional[Any]:
        """Publishes an A2AMessage with priority routing, status tracking, and waterfall recording."""
        self._history.append(message)
        logger.debug(
            f"A2A [{message.priority.value}] [{message.message_type.value}]: "
            f"{message.sender_id} -> {message.recipient_id} ({message.action})"
        )

        # Cross-Stack ZMQ Routing
        if self.zmq_bridge and message.sender_id != "cpp_engine":
            if message.recipient_id == "*" or message.recipient_id == "cpp_engine":
                self.zmq_bridge.send_to_cpp(message.action, message.payload)

        # Direct Target Agent Delivery
        if message.recipient_id != "*" and message.recipient_id in self._agent_handlers:
            result = await self._invoke_handler(message.recipient_id, message)

            # If this is a reply to a pending correlation, resolve the future
            if message.correlation_id and message.correlation_id in self._pending_replies:
                future = self._pending_replies.pop(message.correlation_id)
                if not future.done():
                    future.set_result(result)

            return result

        # Broadcast Delivery
        results = []
        if message.recipient_id == "*":
            for agent_id in list(self._agent_handlers.keys()):
                if agent_id != message.sender_id:
                    try:
                        res = await self._invoke_handler(agent_id, message)
                        results.append(res)
                    except Exception as e:
                        logger.warning(f"Broadcast to '{agent_id}' failed: {e}")

        # Topic Action Subscribers
        if message.action in self._listeners:
            for cb in self._listeners[message.action]:
                if asyncio.iscoroutinefunction(cb):
                    await cb(message)
                else:
                    cb(message)

        return results if results else None

    async def fan_out(self, messages: List[A2AMessage], timeout_sec: float = 15.0) -> List[Any]:
        """Concurrent fan-out dispatch with strict Circuit-Breaker timeout bounds.
        Ensures orchestrator never stalls if a single agent hangs.
        """
        tasks = [asyncio.create_task(self.publish(msg)) for msg in messages]
        done, pending = await asyncio.wait(tasks, timeout=timeout_sec)
        
        for p in pending:
            p.cancel()
            logger.warning(f"CIRCUIT BREAKER TRIPPED: Agent timed out during fan-out dispatch")
        
        results = []
        for task in tasks:
            if task in done:
                try:
                    results.append(task.result())
                except Exception as e:
                    results.append(e)
            else:
                results.append(Exception("CircuitBreakerTripped: Task timed out"))
        return results

    async def request_reply(self, message: A2AMessage, timeout_sec: float = 30.0) -> Optional[Any]:
        """Send a message and await a correlated reply (async request-reply pattern)."""
        correlation_id = message.correlation_id or message.message_id
        message.correlation_id = correlation_id
        loop = asyncio.get_event_loop()
        future = loop.create_future()
        self._pending_replies[correlation_id] = future

        await self.publish(message)

        # If publish already resolved the future via direct handler, return immediately
        if future.done():
            return future.result()

        # Otherwise wait for async correlated reply
        try:
            return await asyncio.wait_for(future, timeout=timeout_sec)
        except asyncio.TimeoutError:
            self._pending_replies.pop(correlation_id, None)
            logger.warning(f"Request-reply timeout for correlation_id='{correlation_id}'")
            return None

    # Alias for dispatching messages
    dispatch_message = publish

    def get_history(self, limit: int = 50) -> List[A2AMessage]:
        return self._history[-limit:]

    def get_waterfall(self, limit: int = 100) -> List[Dict[str, Any]]:
        """Returns the observable communication waterfall timeline for telemetry display."""
        return [entry.to_dict() for entry in self._waterfall[-limit:]]

    def get_waterfall_summary(self) -> Dict[str, Any]:
        """Returns aggregate statistics about agent communication patterns."""
        if not self._waterfall:
            return {"total_messages": 0, "agents_active": 0}

        total = len(self._waterfall)
        agents_seen = set()
        total_latency = 0.0
        error_count = 0
        action_counts: Dict[str, int] = {}

        for entry in self._waterfall:
            agents_seen.add(entry.source)
            agents_seen.add(entry.target)
            total_latency += entry.latency_ms
            if entry.status.startswith("ERROR"):
                error_count += 1
            action_counts[entry.action] = action_counts.get(entry.action, 0) + 1

        return {
            "total_messages": total,
            "agents_active": len(agents_seen),
            "avg_latency_ms": round(total_latency / total, 3),
            "error_count": error_count,
            "success_rate_pct": round((total - error_count) / total * 100, 1),
            "top_actions": sorted(action_counts.items(), key=lambda x: x[1], reverse=True)[:5],
            "agent_statuses": self.get_all_agent_statuses()
        }

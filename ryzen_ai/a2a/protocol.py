"""
Agent-to-Agent (A2A) Communication Protocol Specification.
Defines message envelopes, schemas, capability cards, priority levels,
and payload standards for production-grade inter-agent messaging.
"""

import time
import uuid
from enum import Enum
from typing import Dict, Any, Optional, List, Literal
from pydantic import BaseModel, Field


class A2AMessageType(str, Enum):
    TASK_REQUEST = "task_request"
    TASK_RESPONSE = "task_response"
    HANDOFF = "handoff"
    HEARTBEAT = "heartbeat"
    BROADCAST = "broadcast"
    TELEMETRY = "telemetry"
    ERROR = "error"
    CAPABILITY_QUERY = "capability_query"
    CAPABILITY_RESPONSE = "capability_response"
    STATUS_UPDATE = "status_update"
    DELEGATION_CHAIN = "delegation_chain"


class A2AMessagePriority(str, Enum):
    """Message priority levels for bus routing and queue ordering."""
    CRITICAL = "CRITICAL"     # Security, hardware faults — immediate processing
    HIGH = "HIGH"             # Pipeline orchestration steps
    NORMAL = "NORMAL"         # Standard agent-to-agent tasks
    LOW = "LOW"               # Background telemetry, logging
    BACKGROUND = "BACKGROUND" # Deferred consciousness deposits


class AgentCapabilityCard(BaseModel):
    """Declares what an agent can do — used for capability-based routing."""
    agent_id: str
    agent_name: str
    supported_actions: List[str]
    categories: List[str] = Field(default_factory=list)
    max_concurrent_tasks: int = 1
    description: str = ""


class AgentStatus(str, Enum):
    IDLE = "IDLE"
    BUSY = "BUSY"
    WAITING_ON_DEPENDENCY = "WAITING_ON_DEPENDENCY"
    SYNTHESIZING_CODE = "SYNTHESIZING_CODE"
    HARDWARE_EXECUTION = "HARDWARE_EXECUTION"
    ERROR = "ERROR"
    OFFLINE = "OFFLINE"

class AgentStateRecord(BaseModel):
    """Deep State Awareness Tracker for an A2A Subagent."""
    agent_id: str
    status: AgentStatus = AgentStatus.IDLE
    current_action: Optional[str] = None
    active_task_id: Optional[str] = None
    last_state_change: float = Field(default_factory=time.time)
    tasks_completed: int = 0
    total_compute_time: float = 0.0
    memory_footprint_kb: float = 0.0


class AgentHandoffEnvelope(BaseModel):
    """Schema for a formal Agent-to-Agent Handoff transaction."""
    handoff_id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    source_agent_id: str
    target_agent_id: str
    action: str
    context_state: Dict[str, Any] = Field(default_factory=dict)
    task_goal: str = ""
    handoff_rationale: str = ""
    delegation_chain: List[str] = Field(default_factory=list)
    timestamp: float = Field(default_factory=time.time)


class A2AMessage(BaseModel):
    """Uniform A2A Communication Envelope with priority, correlation, and delegation support."""
    message_id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    sender_id: str = Field(..., description="ID of the originating agent")
    recipient_id: str = Field(default="*", description="ID of target agent, or '*' for broadcast")
    message_type: A2AMessageType = Field(default=A2AMessageType.TASK_REQUEST)
    priority: A2AMessagePriority = Field(default=A2AMessagePriority.NORMAL)
    task_id: Optional[str] = Field(default=None, description="Correlation ID for async task tracking")
    correlation_id: Optional[str] = Field(default=None, description="Links request to response for async reply tracking")
    action: str = Field(..., description="Specific command or event name")
    payload: Dict[str, Any] = Field(default_factory=dict)
    handoff: Optional[AgentHandoffEnvelope] = Field(default=None)
    delegation_chain: List[str] = Field(default_factory=list, description="Ordered list of agents this message has traversed")
    timestamp: float = Field(default_factory=time.time)


class A2AResponse(BaseModel):
    """Standardized Response returned by A2A Agents."""
    task_id: str
    status: Literal["SUCCESS", "RUNNING", "FAILED"] = Field(default="SUCCESS")
    agent_id: str
    result: Dict[str, Any] = Field(default_factory=dict)
    error_message: Optional[str] = Field(default=None)
    elapsed_sec: float = Field(default=0.0)
    delegation_chain: List[str] = Field(default_factory=list)

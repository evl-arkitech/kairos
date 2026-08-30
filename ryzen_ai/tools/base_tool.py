"""
Abstract Base Tool Interface for AMD Ryzen AI Kairos Agentic Framework.
Enables pluggable, self-contained tool capabilities for all subagents.
"""

from abc import ABC, abstractmethod
import time
import logging
from typing import Dict, Any, Optional
from pydantic import BaseModel, Field

logger = logging.getLogger("ryzen_ai.tools.base")


class ToolResult(BaseModel):
    """Standardized result envelope returned by agent tools."""
    tool_name: str
    status: str  # "SUCCESS" or "FAILED"
    output: Dict[str, Any]
    error_message: Optional[str] = None
    execution_time_sec: float
    timestamp: float = Field(default_factory=time.time)


class BaseTool(ABC):
    """
    Abstract Base Class for Agentic Tools.
    """

    def __init__(self, tool_name: str, description: str, category: str = "GENERAL"):
        self.tool_name = tool_name
        self.description = description
        self.category = category

    @abstractmethod
    def execute(self, params: Dict[str, Any]) -> Dict[str, Any]:
        """Executes the tool logic synchronously or asynchronously."""
        pass

    def run(self, params: Dict[str, Any]) -> ToolResult:
        """Wrapper method that measures execution time and captures errors."""
        start_time = time.time()
        logger.info(f"🛠️ [TOOL EXECUTION] Running tool '{self.tool_name}' with params: {list(params.keys())}")
        try:
            res = self.execute(params)
            elapsed = time.time() - start_time
            return ToolResult(
                tool_name=self.tool_name,
                status="SUCCESS",
                output=res if isinstance(res, dict) else {"result": res},
                execution_time_sec=elapsed
            )
        except Exception as e:
            elapsed = time.time() - start_time
            logger.error(f"❌ [TOOL FAILURE] Tool '{self.tool_name}' failed: {e}")
            return ToolResult(
                tool_name=self.tool_name,
                status="FAILED",
                output={},
                error_message=str(e),
                execution_time_sec=elapsed
            )

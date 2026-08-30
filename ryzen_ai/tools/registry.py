"""
Central Agent Tool Registry for AMD Ryzen AI Kairos Ecosystem.
Manages tool discovery, permission auditing, and dynamic tool execution across all subagents.
"""

import logging
from typing import Dict, Any, List, Optional

from ryzen_ai.tools.base_tool import BaseTool, ToolResult
from ryzen_ai.tools.system_tools import SystemCommandTool, LocalFileIOSpecTool, DatabaseQueryTool
from ryzen_ai.tools.ai_tools import (
    ONNXModelCompilerTool,
    VectorSearchTool,
    CodeASTInspectorTool,
    FidelityAuditorTool,
    AlgorithmBenchmarkTool,
    MasterStrategistTool,
    GameStudioTool,
    WebRetrievalTool,
    WeatherTelemetryTool,
    MemoryAccessTool
)

logger = logging.getLogger("ryzen_ai.tools.registry")


class AgentToolRegistry:
    """
    Registry holding tool instances for a specific agent.
    No longer a global singleton. Agents only load the tools they explicitly request.
    """

    def __init__(self, requested_tools: Optional[List[str]] = None):
        self.tools: Dict[str, BaseTool] = {}
        if requested_tools is not None:
            self._register_requested_tools(requested_tools)

    def _register_requested_tools(self, requested_tools: List[str]) -> None:
        """Registers only the explicitly requested tools."""
        tool_classes = {
            "system_command_tool": SystemCommandTool,
            "local_file_io_tool": LocalFileIOSpecTool,
            "database_query_tool": DatabaseQueryTool,
            "onnx_model_compiler_tool": ONNXModelCompilerTool,
            "vector_search_tool": VectorSearchTool,
            "code_ast_inspector_tool": CodeASTInspectorTool,
            "fidelity_auditor_tool": FidelityAuditorTool,
            "algorithm_benchmark_tool": AlgorithmBenchmarkTool,
            "master_strategist_tool": MasterStrategistTool,
            "game_studio_tool": GameStudioTool,
            "web_retrieval_tool": WebRetrievalTool,
            "weather_telemetry_tool": WeatherTelemetryTool,
            "memory_access_tool": MemoryAccessTool
        }
        for tool_name in requested_tools:
            if tool_name in tool_classes:
                self.register_tool(tool_classes[tool_name]())
            else:
                logger.warning(f"Tool '{tool_name}' requested but not found in available tool classes.")

    def register_tool(self, tool: BaseTool) -> None:
        """Registers a new tool into the registry."""
        self.tools[tool.tool_name] = tool
        logger.info(f"Registered Agent Tool: '{tool.tool_name}' ({tool.category})")

    def get_tool(self, tool_name: str) -> Optional[BaseTool]:
        """Retrieves a tool instance by name."""
        return self.tools.get(tool_name)

    def execute_tool(self, tool_name: str, params: Dict[str, Any]) -> ToolResult:
        """Executes a registered tool by name with specified parameters."""
        tool = self.get_tool(tool_name)
        if not tool:
            raise KeyError(f"Tool '{tool_name}' is not registered in AgentToolRegistry.")
        return tool.run(params)

    def list_tools(self) -> List[Dict[str, str]]:
        """Returns a list of all registered tool metadata."""
        return [
            {
                "tool_name": t.tool_name,
                "category": t.category,
                "description": t.description
            }
            for t in self.tools.values()
        ]

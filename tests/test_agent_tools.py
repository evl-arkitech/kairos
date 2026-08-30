"""
Unit Tests for Agentic Tools and AgentToolRegistry Framework.
"""

import os
import tempfile
from ryzen_ai.tools.registry import AgentToolRegistry
from ryzen_ai.agents.base import BaseAgent
from ryzen_ai.a2a.bus import A2ABus
from ryzen_ai.a2a.protocol import A2AMessage


class ToolTestAgent(BaseAgent):
    async def handle_message(self, message: A2AMessage):
        if message.action == "run_ast_inspection":
            code = message.payload.get("code", "")
            return self.execute_agent_tool("code_ast_inspector_tool", {"code": code})
        return "OK"


def test_agent_tool_registry():
    registry = AgentToolRegistry()
    tools = registry.list_tools()
    assert len(tools) >= 7

    tool_names = [t["tool_name"] for t in tools]
    assert "system_command_tool" in tool_names
    assert "local_file_io_tool" in tool_names
    assert "database_query_tool" in tool_names
    assert "onnx_model_compiler_tool" in tool_names
    assert "vector_search_tool" in tool_names
    assert "code_ast_inspector_tool" in tool_names
    assert "fidelity_auditor_tool" in tool_names


def test_onnx_model_compiler_tool():
    registry = AgentToolRegistry()
    res = registry.execute_tool("onnx_model_compiler_tool", {"model_name": "ResNet50", "precision": "INT8"})
    assert res.status == "SUCCESS"
    assert res.output["target_ep"] == "VitisAIExecutionProvider"
    assert res.output["sram_tiling_applied"] is True


def test_code_ast_inspector_tool():
    registry = AgentToolRegistry()
    # Valid syntax
    valid_res = registry.execute_tool("code_ast_inspector_tool", {"code": "def hello():\n    return 'world'"})
    assert valid_res.status == "SUCCESS"
    assert valid_res.output["is_syntax_valid"] is True
    assert "hello" in valid_res.output["functions_found"]

    # Invalid syntax
    invalid_res = registry.execute_tool("code_ast_inspector_tool", {"code": "def hello(:\n    return"})
    assert invalid_res.status == "SUCCESS"
    assert invalid_res.output["is_syntax_valid"] is False


def test_file_io_tool():
    with tempfile.TemporaryDirectory() as tmp_dir:
        test_file = os.path.join(tmp_dir, "test.txt")
        registry = AgentToolRegistry()

        # Write
        w_res = registry.execute_tool("local_file_io_tool", {"action": "write", "file_path": test_file, "content": "EVOLV3D"})
        assert w_res.status == "SUCCESS"

        # Read
        r_res = registry.execute_tool("local_file_io_tool", {"action": "read", "file_path": test_file})
        assert r_res.status == "SUCCESS"
        assert r_res.output["content"] == "EVOLV3D"


def test_agent_tool_execution():
    bus = A2ABus()
    agent = ToolTestAgent("tool_agent", bus)

    res = agent.execute_agent_tool("code_ast_inspector_tool", {"code": "class EVOLV3D:\n    pass"})
    assert res.status == "SUCCESS"
    assert "EVOLV3D" in res.output["classes_found"]

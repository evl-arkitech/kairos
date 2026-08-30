"""
System, File I/O, and Database Tools for AMD Ryzen AI Kairos Agent.
"""

import os
import subprocess
import logging
from typing import Dict, Any

from ryzen_ai.tools.base_tool import BaseTool
from ryzen_ai.db.local_db import LocalDatabaseEngine

logger = logging.getLogger("ryzen_ai.tools.system")


class SystemCommandTool(BaseTool):
    """Executes local system information checks and safe CLI diagnostic commands."""

    def __init__(self):
        super().__init__(
            tool_name="system_command_tool",
            description="Executes system diagnostic commands and inspects hardware processes.",
            category="SYSTEM"
        )

    def execute(self, params: Dict[str, Any]) -> Dict[str, Any]:
        command = params.get("command", "python --version")
        # Restrict dangerous destructive commands
        banned = ["rmdir /s", "del /f /s", "format", "drop database"]
        if any(b in command.lower() for b in banned):
            raise PermissionError(f"Command '{command}' violates security policy.")

        res = subprocess.run(command, shell=True, capture_output=True, text=True, timeout=10)
        return {
            "command": command,
            "exit_code": res.returncode,
            "stdout": res.stdout.strip(),
            "stderr": res.stderr.strip()
        }


class LocalFileIOSpecTool(BaseTool):
    """High-performance file reader, writer, and file system auditor."""

    def __init__(self):
        super().__init__(
            tool_name="local_file_io_tool",
            description="Reads, writes, and inspects files in the local workspace.",
            category="FILE_IO"
        )

    def execute(self, params: Dict[str, Any]) -> Dict[str, Any]:
        action = params.get("action", "read")
        file_path = params.get("file_path", "")

        if not file_path:
            raise ValueError("Parameter 'file_path' is required.")

        abs_path = os.path.abspath(file_path)

        if action == "read":
            if not os.path.exists(abs_path):
                raise FileNotFoundError(f"File not found: '{abs_path}'")
            with open(abs_path, "r", encoding="utf-8", errors="ignore") as f:
                content = f.read()
            return {
                "action": "read",
                "file_path": abs_path,
                "size_bytes": len(content.encode("utf-8")),
                "line_count": len(content.splitlines()),
                "content": content
            }

        elif action == "write":
            content = params.get("content", "")
            os.makedirs(os.path.dirname(abs_path), exist_ok=True)
            with open(abs_path, "w", encoding="utf-8") as f:
                f.write(content)
            return {
                "action": "write",
                "file_path": abs_path,
                "bytes_written": len(content.encode("utf-8")),
                "status": "SUCCESS"
            }

        elif action == "list_dir":
            if not os.path.exists(abs_path):
                raise FileNotFoundError(f"Directory not found: '{abs_path}'")
            items = os.listdir(abs_path)
            return {
                "action": "list_dir",
                "dir_path": abs_path,
                "item_count": len(items),
                "items": items[:50]
            }

        raise ValueError(f"Unknown action: '{action}'")


class DatabaseQueryTool(BaseTool):
    """Executes SQL queries and analytical queries against evolv3d_local.db."""

    def __init__(self):
        super().__init__(
            tool_name="database_query_tool",
            description="Queries the offline SQLite database for memories, thoughts, and telemetry.",
            category="DATABASE"
        )
        self.db = LocalDatabaseEngine()

    def execute(self, params: Dict[str, Any]) -> Dict[str, Any]:
        query_type = params.get("query_type", "summary")

        if query_type == "summary":
            return self.db.get_offline_db_summary()

        elif query_type == "fetch_memories":
            memories = self.db.fetch_all_agent_memories()
            return {"memories_count": len(memories), "memories": memories[:10]}

        elif query_type == "fetch_thoughts":
            thoughts = self.db.fetch_all_consciousness_thoughts()
            return {"thoughts_count": len(thoughts), "thoughts": thoughts[:10]}

        raise ValueError(f"Unknown query_type: '{query_type}'")

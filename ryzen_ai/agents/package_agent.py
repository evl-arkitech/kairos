"""
Package & Modulation Handler Agent for AMD Ryzen AI A2A Ecosystem.
Sole purpose: Capability modulation, dependency installation & upgrades, and vector graph memory chunking.
"""

import time
import logging
from typing import Any, Optional

from ryzen_ai.agents.base import BaseAgent
from ryzen_ai.a2a.protocol import A2AMessage, A2AResponse
from ryzen_ai.packages.modulation import ModulationManager
from ryzen_ai.packages.dependency import DependencyManager
from ryzen_ai.packages.vector_graph import VectorGraphChunker
from ryzen_ai.memory.memory_store import AgentMemoryStore

logger = logging.getLogger("ryzen_ai.agents.package")


class PackageAgent(BaseAgent):
    """
    Dedicated Agent for Modulation, Dependency Management, and Vector Graph Memory Chunking.
    """

    def __init__(self, agent_id: str = "package_agent", bus=None, memory_store: Optional[AgentMemoryStore] = None):
        super().__init__(agent_id, bus, None, requested_tools=['vector_search_tool'])
        self.modulation_mgr = ModulationManager()
        self.vector_graph = VectorGraphChunker()

    async def handle_message(self, message: A2AMessage) -> Any:
        start_time = time.time()
        logger.info(f"[{self.agent_id}] Received package/modulation task: '{message.action}' from {message.sender_id}")

        # 1. Dependency Management
        if message.action in ["install_dependency", "upgrade_dependency"]:
            package_name = message.payload.get("package_name")
            if not package_name:
                return A2AResponse(task_id=message.task_id or message.message_id, status="FAILED", agent_id=self.agent_id, error_message="Missing 'package_name'")
            
            res = DependencyManager.install_or_upgrade_package(package_name, upgrade=True)
            elapsed = time.time() - start_time
            return A2AResponse(task_id=message.task_id or message.message_id, status=res["status"], agent_id=self.agent_id, result=res, elapsed_sec=elapsed)

        elif message.action == "audit_dependencies":
            audit = DependencyManager.audit_ai_environment()
            elapsed = time.time() - start_time
            return A2AResponse(task_id=message.task_id or message.message_id, status="SUCCESS", agent_id=self.agent_id, result={"audit": audit}, elapsed_sec=elapsed)

        # 2. Dynamic Modulation Management
        elif message.action == "modulate_capability":
            module_name = message.payload.get("module_name")
            if not module_name:
                return A2AResponse(task_id=message.task_id or message.message_id, status="FAILED", agent_id=self.agent_id, error_message="Missing 'module_name'")
            
            mod = self.modulation_mgr.reload_module(module_name)
            elapsed = time.time() - start_time
            return A2AResponse(task_id=message.task_id or message.message_id, status="SUCCESS" if mod else "FAILED", agent_id=self.agent_id, result={"module": module_name, "active_capabilities": self.modulation_mgr.list_active_capabilities()}, elapsed_sec=elapsed)

        # 3. Vector Graph Memory Chunking & Querying
        elif message.action == "chunk_vector_graph":
            doc_id = message.payload.get("doc_id", "doc_1")
            content = message.payload.get("content") or message.payload.get("text_content") or message.payload.get("text") or ""
            doc_type = message.payload.get("doc_type", "CODE_CHUNK")

            nodes = self.vector_graph.ingest_document_into_graph(doc_id, content, doc_type)
            elapsed = time.time() - start_time
            return A2AResponse(
                task_id=message.task_id or message.message_id,
                status="SUCCESS",
                agent_id=self.agent_id,
                result={
                    "doc_id": doc_id,
                    "chunks_created": len(nodes),
                    "graph_stats": self.vector_graph.get_graph_stats()
                },
                elapsed_sec=elapsed
            )

        elif message.action == "query_vector_graph":
            query_text = message.payload.get("query", "")
            results = self.vector_graph.query_similar_nodes(query_text, top_k=3)
            
            matches = [
                {"node_id": n.node_id, "text": n.text_content, "similarity": score}
                for n, score in results
            ]
            elapsed = time.time() - start_time
            return A2AResponse(
                task_id=message.task_id or message.message_id,
                status="SUCCESS",
                agent_id=self.agent_id,
                result={"query": query_text, "matches": matches},
                elapsed_sec=elapsed
            )

        return A2AResponse(
            task_id=message.task_id or message.message_id,
            status="FAILED",
            agent_id=self.agent_id,
            error_message=f"Unknown package action: {message.action}"
        )

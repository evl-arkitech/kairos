"""
Autonomous Algorithm Agent for AMD Ryzen AI 7 Ecosystem.
Responsible for synthesizing, benchmarking, and dynamically updating advanced mathematical & vector algorithms.
"""

import logging
from typing import Any, Optional

from ryzen_ai.agents.base import BaseAgent
from ryzen_ai.a2a.protocol import A2AMessage, A2AResponse
from ryzen_ai.algorithms.advanced_engine import AdvancedAlgorithmEngine

logger = logging.getLogger("ryzen_ai.agents.algorithm")


class AlgorithmAgent(BaseAgent):
    """
    Subagent managing algorithm optimization, benchmarking, and dynamic updates.
    """

    def __init__(self, agent_id: str, bus: Any, memory_store: Optional[Any] = None):
        super().__init__(agent_id, bus, None, requested_tools=['algorithm_benchmark_tool', 'web_retrieval_tool'])
        self.algo_engine = AdvancedAlgorithmEngine()
        logger.info(f"⚡ AlgorithmAgent '{self.agent_id}' active with {len(self.algo_engine.list_algorithms())} tracked algorithms.")

    async def handle_message(self, message: A2AMessage) -> A2AResponse:
        action = message.action
        payload = message.payload or {}

        logger.info(f"[{self.agent_id}] Received algorithm task: '{action}'")

        if action == "update_algorithm":
            algo_id = payload.get("algorithm_id", "hnsw_vector_knn")
            new_version = payload.get("new_version", "2.6.0-OPTIMIZED")
            new_latency = payload.get("latency_ms", 0.08)
            new_accuracy = payload.get("accuracy_score", 0.998)

            updated = self.algo_engine.update_algorithm(
                algorithm_id=algo_id,
                new_version=new_version,
                latency_ms=new_latency,
                accuracy_score=new_accuracy
            )

            return A2AResponse(
                task_id=message.task_id or message.message_id,
                status="SUCCESS",
                agent_id=self.agent_id,
                result={
                    "status": "ALGORITHM_UPDATED",
                    "updated_algorithm": updated.dict(),
                    "total_algorithms_active": len(self.algo_engine.list_algorithms())
                }
            )

        elif action == "benchmark_algorithms":
            algo_id = payload.get("algorithm_id", "hnsw_vector_knn")
            benchmark = self.algo_engine.benchmark_algorithm(algo_id)

            return A2AResponse(
                task_id=message.task_id or message.message_id,
                status="SUCCESS",
                agent_id=self.agent_id,
                result={
                    "status": "BENCHMARK_COMPLETED",
                    "benchmark_report": benchmark,
                    "all_algorithms": self.algo_engine.list_algorithms()
                }
            )

        elif action == "query_algorithms":
            algorithms = self.algo_engine.list_algorithms()
            return A2AResponse(
                task_id=message.task_id or message.message_id,
                status="SUCCESS",
                agent_id=self.agent_id,
                result={
                    "status": "ALGORITHMS_QUERIED",
                    "algorithm_count": len(algorithms),
                    "algorithms": algorithms
                }
            )

        elif action == "execute_hnsw_knn":
            query_vec = payload.get("query_vector", [0.1] * 16)
            top_k = payload.get("top_k", 3)
            
            matches = self.algo_engine.hnsw_index.search_knn(query_vec, top_k=top_k)
            return A2AResponse(
                task_id=message.task_id or message.message_id,
                status="SUCCESS",
                agent_id=self.agent_id,
                result={
                    "status": "HNSW_SEARCH_COMPLETED",
                    "top_k_matches": matches
                }
            )

        else:
            return A2AResponse(
                task_id=message.task_id or message.message_id,
                status="SUCCESS",
                agent_id=self.agent_id,
                result={"status": "IGNORED", "reason": f"Action '{action}' is handled by peer subagents."}
            )

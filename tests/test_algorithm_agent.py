"""
Unit Tests for AdvancedAlgorithmEngine and AlgorithmAgent Subagent.
"""

import asyncio
from ryzen_ai.algorithms.advanced_engine import AdvancedAlgorithmEngine, HNSWVectorIndex
from ryzen_ai.agents.algorithm_agent import AlgorithmAgent
from ryzen_ai.a2a.bus import A2ABus
from ryzen_ai.a2a.protocol import A2AMessage
from ryzen_ai.tools.registry import AgentToolRegistry


def test_advanced_algorithm_engine():
    engine = AdvancedAlgorithmEngine()
    algos = engine.list_algorithms()
    assert len(algos) >= 4

    algo_ids = [a["algorithm_id"] for a in algos]
    assert "hnsw_vector_knn" in algo_ids
    assert "adaptive_precision_quantizer" in algo_ids

    # Update algorithm
    updated = engine.update_algorithm("hnsw_vector_knn", "3.0.0-PROD", 0.05, 0.999)
    assert updated.version == "3.0.0-PROD"
    assert updated.latency_ms == 0.05

    # Benchmark algorithm
    bm = engine.benchmark_algorithm("hnsw_vector_knn")
    assert bm["benchmark_status"] == "OPTIMAL"


def test_hnsw_vector_index():
    index = HNSWVectorIndex(vector_dim=4, M=4)
    index.insert("node_1", [1.0, 0.0, 0.0, 0.0])
    index.insert("node_2", [0.9, 0.1, 0.0, 0.0])
    index.insert("node_3", [0.0, 0.0, 1.0, 0.0])

    matches = index.search_knn([1.0, 0.0, 0.0, 0.0], top_k=2)
    assert len(matches) == 2
    assert matches[0][0] == "node_1"
    assert matches[1][0] == "node_2"


def test_algorithm_agent_bus_integration():
    async def _run():
        bus = A2ABus()
        agent = AlgorithmAgent("algorithm_agent", bus)

        # 1. Query algorithms
        msg_query = A2AMessage(
            sender_id="kairos",
            recipient_id="algorithm_agent",
            action="query_algorithms",
            payload={}
        )
        res_query = await bus.publish(msg_query)
        assert res_query.status == "SUCCESS"
        assert res_query.result["algorithm_count"] >= 4

        # 2. Update algorithm
        msg_update = A2AMessage(
            sender_id="kairos",
            recipient_id="algorithm_agent",
            action="update_algorithm",
            payload={"algorithm_id": "hnsw_vector_knn", "new_version": "3.5.0-NEURAL", "latency_ms": 0.03}
        )
        res_update = await bus.publish(msg_update)
        assert res_update.status == "SUCCESS"
        assert res_update.result["updated_algorithm"]["version"] == "3.5.0-NEURAL"

    asyncio.run(_run())


def test_algorithm_benchmark_tool():
    registry = AgentToolRegistry()

    # List
    res_list = registry.execute_tool("algorithm_benchmark_tool", {"action": "list"})
    assert res_list.status == "SUCCESS"
    assert len(res_list.output["algorithms"]) >= 4

    # Update
    res_update = registry.execute_tool("algorithm_benchmark_tool", {
        "action": "update",
        "algorithm_id": "adaptive_precision_quantizer",
        "new_version": "4.0.0-ULTRA"
    })
    assert res_update.status == "SUCCESS"
    assert res_update.output["algorithm"]["version"] == "4.0.0-ULTRA"

"""
Unit Tests for Modulation Manager, Dependency Manager, Vector Graph Chunker, and PackageAgent.
"""

import asyncio
from ryzen_ai.packages.modulation import ModulationManager
from ryzen_ai.packages.dependency import DependencyManager
from ryzen_ai.packages.vector_graph import VectorGraphChunker, GraphNode
from ryzen_ai.agents.package_agent import PackageAgent
from ryzen_ai.a2a.bus import A2ABus
from ryzen_ai.a2a.protocol import A2AMessage


def test_modulation_manager():
    mod_mgr = ModulationManager()
    mod_mgr.register_capability("fast_npu_matmul", lambda x: x)
    assert "fast_npu_matmul" in mod_mgr.list_active_capabilities()


def test_dependency_manager():
    audit = DependencyManager.audit_ai_environment()
    assert "pydantic" in audit
    assert audit["pydantic"] == "INSTALLED"


def test_vector_graph_chunker():
    chunker = VectorGraphChunker()
    doc_text = "AMD Ryzen AI 7 XDNA 2 NPU DirectML Execution Provider ONNX Runtime Acceleration"
    nodes = chunker.ingest_document_into_graph("test_doc", doc_text, "CODE_CHUNK")
    
    assert len(nodes) > 0
    assert isinstance(nodes[0], GraphNode)
    assert len(nodes[0].vector_embedding) == 16

    # Test Vector Cosine Similarity Search
    query_results = chunker.query_similar_nodes("XDNA NPU Acceleration", top_k=1)
    assert len(query_results) == 1
    assert query_results[0][1] > 0.0


def test_package_agent_bus_integration():
    bus = A2ABus()
    agent = PackageAgent("package_agent", bus)

    # Test Chunk Vector Graph Action
    msg = A2AMessage(
        sender_id="kairos",
        recipient_id="package_agent",
        action="chunk_vector_graph",
        payload={"doc_id": "goal_101", "content": "Deploy quantized LLM on AMD NPU", "doc_type": "GOAL_CHUNK"}
    )
    res = asyncio.run(bus.publish(msg))

    assert res.status == "SUCCESS"
    assert res.result["chunks_created"] > 0

    # Test Query Vector Graph Action
    query_msg = A2AMessage(
        sender_id="kairos",
        recipient_id="package_agent",
        action="query_vector_graph",
        payload={"query": "quantized LLM"}
    )
    query_res = asyncio.run(bus.publish(query_msg))

    assert query_res.status == "SUCCESS"
    assert len(query_res.result["matches"]) > 0

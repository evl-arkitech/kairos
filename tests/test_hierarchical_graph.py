"""
Unit Tests for Hierarchical Community Graph Clustering Engine.
"""

from ryzen_ai.memory.hierarchical_graph import HierarchicalCommunityGraphEngine


def test_hierarchical_graph_clustering_and_search():
    engine = HierarchicalCommunityGraphEngine(num_clusters=4)

    # 1. Test Community Graph Construction
    clusters = engine.build_hierarchical_communities()
    assert len(clusters) > 0
    for c in clusters:
        assert c.cohesion_score > 0.8
        assert c.centroid_vector is not None

    # 2. Test 2-Level Hierarchical Search
    results = engine.hierarchical_search("PBR Direct3D 12 Shaders", top_k=2)
    assert len(results) > 0
    assert results[0][1] > 0.0

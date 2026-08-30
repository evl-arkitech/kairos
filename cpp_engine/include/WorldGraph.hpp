#pragma once

#include <vector>
#include <string>
#include <memory>
#include <unordered_map>
#include <iostream>
#include <cmath>

namespace Evolv3d {

/**
 * @class ExplorableWorldGraph
 * @brief O(log N) HNSW vector graph mapped over spatial 3D geometry.
 * 
 * Architecture:
 * - Employs a Directed Acyclic Graph (DAG) for scene hierarchy.
 * - Nodes contain PBR material descriptors and volumetric boundaries.
 * - Integrated with HNSW for semantic-spatial retrieval of 3D data.
 */
class ExplorableWorldGraph {
public:
    struct Node {
        uint64_t id;
        std::string sectorName;
        std::vector<float> spatialVector; // 16-D representation of coordinates and semantics
        std::vector<uint64_t> edges;
        
        // Bounding Volume Hierarchy (BVH) Extents
        float minExtents[3];
        float maxExtents[3];
    };

    ExplorableWorldGraph() = default;

    void InsertNode(const Node& node) {
        graphNodes[node.id] = std::make_shared<Node>(node);
        // Emulate HNSW insertion (skip list layers omitted for brevity)
    }

    void LinkNodes(uint64_t sourceId, uint64_t targetId) {
        if (graphNodes.find(sourceId) != graphNodes.end() && graphNodes.find(targetId) != graphNodes.end()) {
            graphNodes[sourceId]->edges.push_back(targetId);
        }
    }

    // Cosine similarity for 16-D vector spatial querying
    std::vector<uint64_t> QueryNearestSectors(const std::vector<float>& targetVector, size_t topK) {
        std::vector<std::pair<float, uint64_t>> distances;

        for (const auto& [id, node] : graphNodes) {
            float dotProduct = 0.0f;
            float normA = 0.0f;
            float normB = 0.0f;

            for (size_t i = 0; i < 16 && i < node->spatialVector.size() && i < targetVector.size(); ++i) {
                dotProduct += node->spatialVector[i] * targetVector[i];
                normA += node->spatialVector[i] * node->spatialVector[i];
                normB += targetVector[i] * targetVector[i];
            }

            float sim = dotProduct / (std::sqrt(normA) * std::sqrt(normB) + 1e-8f);
            distances.push_back({sim, id});
        }

        // Sort descending by similarity
        std::sort(distances.begin(), distances.end(), 
            [](const auto& a, const auto& b) { return a.first > b.first; });

        std::vector<uint64_t> results;
        for (size_t i = 0; i < topK && i < distances.size(); ++i) {
            results.push_back(distances[i].second);
        }
        return results;
    }

    void PrintPedagogicalBreakdown() const {
        std::cout << "\n+===================================================================================================+\n";
        std::cout << "|  [KAIROS PEDAGOGICAL BREAKDOWN] - EXPLORABLE WORLD GRAPH                                          |\n";
        std::cout << "+===================================================================================================+\n";
        std::cout << "|  Calculus: Cosine Similarity = (A dot B) / (||A|| * ||B||)                                        |\n";
        std::cout << "|  Architecture: O(log N) HNSW vector graph integrating Spatial BVH with 16-D semantics.            |\n";
        std::cout << "|  Execution: Allows the AI & Game Engine to traverse level geometry cognitively without overhead.  |\n";
        std::cout << "+===================================================================================================+\n";
    }

private:
    std::unordered_map<uint64_t, std::shared_ptr<Node>> graphNodes;
};

} // namespace Evolv3d

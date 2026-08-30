// ============================================================================
// EVOLV3D ARKITECHTURE - C-API BRIDGE FOR HNSW MEMORY
// COMPILATION TARGET: DLL (Dynamic Link Library) for Python ctypes MCP
// ============================================================================

#include "McpHnswMemory.hpp"

// Global instance to hold the memory graph state in the shared library
static evolv3d::mcp::memory::HnswMemoryGraph* g_memoryGraph = nullptr;

extern "C" {
    __declspec(dllexport) void InitializeMemoryGraph() {
        if (!g_memoryGraph) {
            g_memoryGraph = new evolv3d::mcp::memory::HnswMemoryGraph();
        }
    }

    __declspec(dllexport) void InjectMemory(uint32_t id, const float* embedding, size_t size) {
        if (g_memoryGraph && embedding && size > 0) {
            std::vector<float> emb(embedding, embedding + size);
            g_memoryGraph->InjectMemory(id, emb);
        }
    }

    __declspec(dllexport) uint32_t RetrieveNearestContext(const float* embedding, size_t size) {
        if (g_memoryGraph && embedding && size > 0) {
            std::vector<float> queryEmb(embedding, embedding + size);
            return g_memoryGraph->RetrieveNearestContext(queryEmb);
        }
        return 0; // Null state fallback
    }

    __declspec(dllexport) void ShutdownMemoryGraph() {
        if (g_memoryGraph) {
            delete g_memoryGraph;
            g_memoryGraph = nullptr;
        }
    }
}

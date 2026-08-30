-- E V O L V 3 D  A R K I T E C H T U R E
-- D1 Migration Schema for Cloudflare MCP Server
-- Mirrors the local evolv3d_local.db for edge queries.

CREATE TABLE IF NOT EXISTS world_graph_nodes (
    id TEXT PRIMARY KEY,
    sector_name TEXT NOT NULL,
    spatial_vector TEXT NOT NULL, -- JSON array string of 16-D floats
    edges TEXT NOT NULL -- JSON array string of edge IDs
);

CREATE TABLE IF NOT EXISTS agent_memories (
    memory_id TEXT PRIMARY KEY,
    timestamp DATETIME DEFAULT CURRENT_TIMESTAMP,
    context TEXT NOT NULL,
    agent_id TEXT NOT NULL,
    importance_score REAL DEFAULT 0.0
);

-- Indexes for spatial querying and time-series memory retrieval
CREATE INDEX IF NOT EXISTS idx_sector_name ON world_graph_nodes(sector_name);
CREATE INDEX IF NOT EXISTS idx_memory_agent ON agent_memories(agent_id, timestamp DESC);

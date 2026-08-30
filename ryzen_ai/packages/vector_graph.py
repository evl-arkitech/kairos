"""
Vector Graph Memory Chunker and Graph Builder for AMD Ryzen AI A2A Ecosystem.
Chunks information, constructs property vector graphs, and supports cosine similarity retrieval.
"""

import math
import time
import hashlib
import logging
from typing import Dict, Any, List, Optional, Tuple
from pydantic import BaseModel, Field

logger = logging.getLogger("ryzen_ai.packages.vector_graph")


class GraphNode(BaseModel):
    """Schema for a node in the Vector Memory Graph."""
    node_id: str
    label: str
    node_type: str  # "CODE_CHUNK", "MEMORY_ITEM", "HARDWARE_EP", "CONCEPT"
    text_content: str
    vector_embedding: List[float] = Field(default_factory=list)
    metadata: Dict[str, Any] = Field(default_factory=dict)


class GraphEdge(BaseModel):
    """Schema for a directed edge between nodes in the Vector Memory Graph."""
    source_id: str
    target_id: str
    relation_type: str  # "RESOLVES_ERROR", "DEPENDS_ON", "EXECUTED_BY", "SIMILAR_TO"
    weight: float = Field(default=1.0)


class VectorGraphChunker:
    """
    Chunks text/code into semantic units, builds vector property graphs, and queries nodes.
    """

    def __init__(self, embedding_dim: int = 16):
        self.embedding_dim = embedding_dim
        self.nodes: Dict[str, GraphNode] = {}
        self.edges: List[GraphEdge] = []

    def _generate_synthetic_embedding(self, text: str) -> List[float]:
        """Generates a deterministic 16-dimensional vector embedding for semantic search."""
        hash_digest = hashlib.sha256(text.encode("utf-8")).digest()
        vector = []
        for i in range(self.embedding_dim):
            val = (hash_digest[i % len(hash_digest)] / 255.0) * 2.0 - 1.0
            vector.append(round(val, 4))
        
        # Normalize vector to unit length
        norm = math.sqrt(sum(v * v for v in vector)) or 1.0
        return [round(v / norm, 4) for v in vector]

    def generate_embedding(self, text: str) -> List[float]:
        """Public interface for generating vector embeddings."""
        return self._generate_synthetic_embedding(text)

    def chunk_text(self, text: str, chunk_size: int = 200, overlap: int = 40) -> List[str]:
        """Splits large text or code into overlapping text chunks."""
        words = text.split()
        if len(words) <= chunk_size:
            return [text]

        chunks = []
        start = 0
        while start < len(words):
            end = min(start + chunk_size, len(words))
            chunk = " ".join(words[start:end])
            chunks.append(chunk)
            if end >= len(words):
                break
            start += (chunk_size - overlap)
            
        return chunks

    def ingest_document_into_graph(
        self,
        doc_id: str,
        content: str,
        doc_type: str = "CODE_CHUNK",
        metadata: Optional[Dict[str, Any]] = None
    ) -> List[GraphNode]:
        """
        Chunks text, creates GraphNodes with vector embeddings, and builds graph edges.
        """
        raw_chunks = self.chunk_text(content)
        created_nodes = []

        logger.info(f"[VECTOR GRAPH] Ingesting document '{doc_id}' into {len(raw_chunks)} graph chunks...")

        for idx, chunk_text in enumerate(raw_chunks):
            node_id = f"{doc_id}_chunk_{idx}"
            embedding = self._generate_synthetic_embedding(chunk_text)

            node = GraphNode(
                node_id=node_id,
                label=f"{doc_id} Chunk {idx}",
                node_type=doc_type,
                text_content=chunk_text,
                vector_embedding=embedding,
                metadata=metadata or {}
            )

            self.nodes[node_id] = node
            created_nodes.append(node)

            # Persist to Local SQLite Database
            try:
                from ryzen_ai.db.local_db import LocalDatabaseEngine
                LocalDatabaseEngine().save_vector_graph_node(
                    node_id=node.node_id,
                    label=node.label,
                    node_type=node.node_type,
                    text_content=node.text_content,
                    vector_embedding=node.vector_embedding,
                    metadata=node.metadata,
                    timestamp=time.time()
                )
            except Exception as e:
                logger.error(f"Error persisting vector graph node to db: {e}")

            # Link sequential chunks in graph
            if idx > 0:
                prev_node_id = f"{doc_id}_chunk_{idx-1}"
                edge = GraphEdge(
                    source_id=prev_node_id,
                    target_id=node_id,
                    relation_type="SEQUENTIAL_FLOW",
                    weight=0.9
                )
                self.edges.append(edge)

        return created_nodes

    def query_similar_nodes(self, query_text: str, top_k: int = 3) -> List[Tuple[GraphNode, float]]:
        """
        Queries the vector graph using cosine similarity against the target query text.
        """
        query_vec = self._generate_synthetic_embedding(query_text)
        scores = []

        for node_id, node in self.nodes.items():
            # Calculate cosine similarity dot product
            sim = sum(q * n for q, n in zip(query_vec, node.vector_embedding))
            scores.append((node, sim))

        # Sort by similarity descending
        scores.sort(key=lambda item: item[1], reverse=True)
        return scores[:top_k]

    def get_graph_stats(self) -> Dict[str, Any]:
        """Returns total node and edge counts in vector memory graph."""
        return {
            "total_nodes": len(self.nodes),
            "total_edges": len(self.edges),
            "node_types": list(set(n.node_type for n in self.nodes.values()))
        }

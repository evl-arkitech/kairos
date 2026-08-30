"""
Global Consciousness Pool for AMD Ryzen AI A2A Ecosystem.
Enables cross-agent collective memory sharing, semantic vector indexing, and local SQLite DB persistence.
"""

import os
import json
import time
import math
import logging
from typing import Dict, List, Tuple, Optional
from pydantic import BaseModel, Field

from ryzen_ai.db.local_db import LocalDatabaseEngine

logger = logging.getLogger("ryzen_ai.consciousness")

CONSCIOUSNESS_STORAGE_FILE = os.path.abspath(
    os.path.join(os.path.dirname(__file__), "..", "..", "consciousness_pool.json")
)


class ConsciousnessThought(BaseModel):
    """Schema for shared collective thoughts in the Global Consciousness Pool."""
    thought_id: str
    origin_agent_id: str
    topic: str
    thought_type: str  # "OBSERVATION", "PREDICTED_HAZARD", "DECISION", "LEARNED_RULE"
    content: str
    importance_score: float = Field(default=0.8, ge=0.0, le=1.0)
    vector_embedding: List[float] = Field(default_factory=list)
    timestamp: float = Field(default_factory=time.time)


class GlobalConsciousnessPool:
    """
    Singleton Global Consciousness Memory Pool.
    Shared across all subagents in the ecosystem.
    Synced to Local SQLite DB (`evolv3d_local.db`).
    """

    _instance = None

    def __new__(cls, storage_path: str = CONSCIOUSNESS_STORAGE_FILE):
        if cls._instance is None:
            cls._instance = super(GlobalConsciousnessPool, cls).__new__(cls)
            cls._instance.storage_path = storage_path
            cls._instance.thoughts: Dict[str, ConsciousnessThought] = {}
            cls._instance.db = LocalDatabaseEngine()
            cls._instance.load_from_disk()
        return cls._instance

    def deposit_thought(
        self,
        origin_agent_id: str,
        topic: str,
        content: str,
        thought_type: str = "OBSERVATION",
        importance_score: float = 0.8
    ) -> ConsciousnessThought:
        """Deposits a new thought into the Global Consciousness Pool."""
        thought_id = f"thought_{topic[:20].replace(' ', '_')}_{int(time.time()*1000)}"
        vector = self.compute_dummy_vector(content)

        thought = ConsciousnessThought(
            thought_id=thought_id,
            origin_agent_id=origin_agent_id,
            topic=topic,
            thought_type=thought_type,
            content=content,
            importance_score=importance_score,
            vector_embedding=vector
        )

        self.thoughts[thought_id] = thought
        logger.info(f"[CONSCIOUSNESS POOL] [{origin_agent_id}] Deposited '{thought_type}' on '{topic}' (Score: {importance_score})")

        # Persist to disk & SQLite Local DB
        self.save_to_disk()
        self.db.save_consciousness_thought(
            thought_id=thought.thought_id,
            origin_agent_id=thought.origin_agent_id,
            topic=thought.topic,
            thought_type=thought.thought_type,
            content=thought.content,
            importance_score=thought.importance_score,
            vector_embedding=thought.vector_embedding,
            timestamp=thought.timestamp
        )

        return thought

    def query_consciousness(
        self,
        topic_query: str = "",
        query_text: Optional[str] = None,
        thought_type: Optional[str] = None,
        top_k: int = 3,
        min_importance: float = 0.5
    ) -> List[Tuple[ConsciousnessThought, float]]:
        """Queries the consciousness pool for thoughts matching the topic query."""
        if not self.thoughts:
            return []

        search_text = query_text or topic_query
        query_vec = self.compute_dummy_vector(search_text)
        scored_thoughts: List[Tuple[ConsciousnessThought, float]] = []

        for thought in self.thoughts.values():
            if thought.importance_score < min_importance:
                continue
            if thought_type and thought.thought_type.lower() != thought_type.lower():
                continue
            similarity = self.cosine_similarity(query_vec, thought.vector_embedding)
            if search_text.lower() in thought.topic.lower() or search_text.lower() in thought.content.lower():
                similarity = max(similarity, 0.85)
            scored_thoughts.append((thought, similarity))

        scored_thoughts.sort(key=lambda x: x[1], reverse=True)
        return scored_thoughts[:top_k]

    def get_recent_consciousness_stream(self, limit: int = 50) -> List[ConsciousnessThought]:
        """Returns recent thoughts sorted by timestamp descending."""
        thoughts_list = list(self.thoughts.values())
        thoughts_list.sort(key=lambda t: t.timestamp, reverse=True)
        return thoughts_list[:limit]

    def get_recent_thoughts(self, limit: int = 20) -> List[ConsciousnessThought]:
        """Alias for get_recent_consciousness_stream, used by dashboard."""
        return self.get_recent_consciousness_stream(limit=limit)

    def get_pool_size(self) -> int:
        """Returns the total number of thoughts in the pool."""
        return len(self.thoughts)

    @staticmethod
    def compute_dummy_vector(text: str, dim: int = 16) -> List[float]:
        """Generates a deterministic 16-D vector embedding from text."""
        vec = [0.0] * dim
        for i, char in enumerate(text):
            vec[i % dim] += ord(char)
        norm = math.sqrt(sum(v * v for v in vec)) or 1.0
        return [v / norm for v in vec]

    @staticmethod
    def cosine_similarity(vec_a: List[float], vec_b: List[float]) -> float:
        """Calculates cosine similarity between two vectors."""
        if not vec_a or not vec_b:
            return 0.0
        dot = sum(a * b for a, b in zip(vec_a, vec_b))
        norm_a = math.sqrt(sum(a * a for a in vec_a)) or 1e-9
        norm_b = math.sqrt(sum(b * b for b in vec_b)) or 1e-9
        return dot / (norm_a * norm_b)

    def save_to_disk(self) -> None:
        """Saves active consciousness pool to JSON disk file (capped to latest 200 thoughts)."""
        try:
            os.makedirs(os.path.dirname(self.storage_path), exist_ok=True)
            # Keep active window of latest 200 thoughts in JSON cache (full history in SQLite)
            sorted_thoughts = sorted(self.thoughts.values(), key=lambda t: t.timestamp, reverse=True)[:200]
            data = [t.model_dump() if hasattr(t, "model_dump") else t.dict() for t in sorted_thoughts]
            with open(self.storage_path, "w", encoding="utf-8") as f:
                json.dump(data, f, indent=2)
        except Exception as e:
            logger.error(f"[CONSCIOUSNESS POOL] Error saving to disk: {e}")

    def load_from_disk(self) -> None:
        """Loads consciousness pool from JSON disk file and syncs active window with local SQLite database."""
        if os.path.exists(self.storage_path):
            try:
                with open(self.storage_path, "r", encoding="utf-8") as f:
                    data = json.load(f)
                    if isinstance(data, list):
                        for item in data:
                            if isinstance(item, dict):
                                thought = ConsciousnessThought(**item)
                                self.thoughts[thought.thought_id] = thought
                logger.info(f"[CONSCIOUSNESS POOL] Loaded {len(self.thoughts)} shared thoughts from storage.")
            except Exception as e:
                logger.error(f"[CONSCIOUSNESS POOL] Error loading from disk: {e}")

        # Sync recent thoughts from Local SQLite DB (limit to 200 for fast memory footprint)
        try:
            db_thoughts = self.db.fetch_all_consciousness_thoughts()[:200]
            for t in db_thoughts:
                if t["thought_id"] not in self.thoughts:
                    vec_embedding = json.loads(t["vector_embedding_json"]) if "vector_embedding_json" in t and t["vector_embedding_json"] else []
                    self.thoughts[t["thought_id"]] = ConsciousnessThought(
                        thought_id=t["thought_id"],
                        origin_agent_id=t["origin_agent_id"],
                        topic=t["topic"],
                        thought_type=t["thought_type"],
                        content=t["content"],
                        importance_score=t["importance_score"],
                        vector_embedding=vec_embedding,
                        timestamp=t["timestamp"]
                    )
        except Exception as e:
            logger.error(f"[CONSCIOUSNESS POOL] Error syncing from SQLite: {e}")

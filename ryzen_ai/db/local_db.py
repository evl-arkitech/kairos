"""
Embedded SQLite Local Database Engine for AMD Ryzen AI Kairos Offline Ecosystem.
Provides zero-network local relational storage, vector graph persistence, and hardware telemetry logging.
"""

import os
import sqlite3
import json
import time
import logging
from typing import Dict, Any, List, Optional

logger = logging.getLogger("ryzen_ai.db")

DB_FILE = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", "evolv3d_local.db"))


class LocalDatabaseEngine:
    """
    Embedded SQLite Local Database for EVOLV3D Offline Ecosystem.
    Stores agent memories, consciousness thoughts, vector graph nodes, and NPU telemetry logs locally.
    """

    _instances: Dict[str, "LocalDatabaseEngine"] = {}

    def __new__(cls, db_path: str = DB_FILE):
        norm_path = os.path.abspath(db_path)
        if norm_path not in cls._instances:
            instance = super(LocalDatabaseEngine, cls).__new__(cls)
            instance.db_path = norm_path
            instance.init_database()
            cls._instances[norm_path] = instance
        return cls._instances[norm_path]

    def get_connection(self) -> sqlite3.Connection:
        """Returns a connected SQLite connection with WAL journal mode for concurrent read/write performance."""
        conn = sqlite3.connect(self.db_path)
        conn.row_factory = sqlite3.Row
        conn.execute("PRAGMA journal_mode=WAL;")
        conn.execute("PRAGMA synchronous=NORMAL;")
        return conn

    def close(self) -> None:
        """Cleans up instance reference for test cleanup."""
        norm_path = os.path.abspath(self.db_path)
        if norm_path in self._instances:
            del self._instances[norm_path]

    def init_database(self) -> None:
        """Creates database tables if they do not already exist."""
        os.makedirs(os.path.dirname(self.db_path), exist_ok=True)
        with self.get_connection() as conn:
            cursor = conn.cursor()

            # 1. Agent Memories Table (4-Step Problem Resolution Records)
            cursor.execute("""
            CREATE TABLE IF NOT EXISTS agent_memories (
                record_id TEXT PRIMARY KEY,
                failing_action TEXT NOT NULL,
                error_type TEXT NOT NULL,
                root_cause TEXT NOT NULL,
                solution TEXT NOT NULL,
                preventative_rule TEXT NOT NULL,
                occurrence_count INTEGER DEFAULT 1,
                timestamp REAL NOT NULL
            )
            """)

            # 2. Global Consciousness Thoughts Table
            cursor.execute("""
            CREATE TABLE IF NOT EXISTS consciousness_thoughts (
                thought_id TEXT PRIMARY KEY,
                origin_agent_id TEXT NOT NULL,
                topic TEXT NOT NULL,
                thought_type TEXT NOT NULL,
                content TEXT NOT NULL,
                importance_score REAL DEFAULT 0.8,
                vector_embedding_json TEXT NOT NULL,
                timestamp REAL NOT NULL
            )
            """)

            # 3. Vector Graph Nodes Table
            cursor.execute("""
            CREATE TABLE IF NOT EXISTS vector_graph_nodes (
                node_id TEXT PRIMARY KEY,
                label TEXT NOT NULL,
                node_type TEXT NOT NULL,
                text_content TEXT NOT NULL,
                vector_embedding_json TEXT NOT NULL,
                metadata_json TEXT NOT NULL,
                timestamp REAL NOT NULL
            )
            """)

            # 4. Hardware Telemetry Logs Table
            cursor.execute("""
            CREATE TABLE IF NOT EXISTS telemetry_logs (
                log_id TEXT PRIMARY KEY,
                npu_utilization REAL NOT NULL,
                power_watts REAL NOT NULL,
                tops_utilized REAL NOT NULL,
                clock_mhz INTEGER NOT NULL,
                timestamp REAL NOT NULL
            )
            """)

            conn.commit()
            logger.info(f"💾 [LOCAL DB INITIALIZED] Offline SQLite Database ready at '{self.db_path}'")

    # --- Agent Memory CRUD ---
    def save_agent_memory(self, record_id: str, failing_action: str, error_type: str, root_cause: str, solution: str, preventative_rule: str, occurrence_count: int, timestamp: float) -> None:
        with self.get_connection() as conn:
            conn.execute("""
            INSERT OR REPLACE INTO agent_memories (record_id, failing_action, error_type, root_cause, solution, preventative_rule, occurrence_count, timestamp)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?)
            """, (record_id, failing_action, error_type, root_cause, solution, preventative_rule, occurrence_count, timestamp))
            conn.commit()

    def insert_agent_memory(self, agent_id: str, action: str, failing_action: Optional[str], error_message: Optional[str], solution: str, preventative_rule: str) -> None:
        """Convenience wrapper for inserting memory records."""
        rec_id = f"mem_{int(time.time()*1000)}"
        fail_act = failing_action or action
        err_type = "PIPELINE_RECORD" if not error_message else "EXECUTION_ERROR"
        root = error_message or f"Completed action '{action}' via agent '{agent_id}'"
        self.save_agent_memory(
            record_id=rec_id,
            failing_action=fail_act,
            error_type=err_type,
            root_cause=root,
            solution=solution,
            preventative_rule=preventative_rule,
            occurrence_count=1,
            timestamp=time.time()
        )

    def fetch_all_agent_memories(self) -> List[Dict[str, Any]]:
        with self.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("SELECT * FROM agent_memories ORDER BY timestamp DESC")
            return [dict(row) for row in cursor.fetchall()]

    # --- Consciousness Thoughts CRUD ---
    def save_consciousness_thought(self, thought_id: str, origin_agent_id: str, topic: str, thought_type: str, content: str, importance_score: float, vector_embedding: List[float], timestamp: float) -> None:
        with self.get_connection() as conn:
            conn.execute("""
            INSERT OR REPLACE INTO consciousness_thoughts (thought_id, origin_agent_id, topic, thought_type, content, importance_score, vector_embedding_json, timestamp)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?)
            """, (thought_id, origin_agent_id, topic, thought_type, content, importance_score, json.dumps(vector_embedding), timestamp))
            conn.commit()

    def fetch_all_consciousness_thoughts(self) -> List[Dict[str, Any]]:
        with self.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("SELECT * FROM consciousness_thoughts ORDER BY timestamp DESC")
            return [dict(row) for row in cursor.fetchall()]

    # --- Vector Graph Nodes CRUD ---
    def save_vector_graph_node(self, node_id: str, label: str, node_type: str, text_content: str, vector_embedding: List[float], metadata: Dict[str, Any], timestamp: float) -> None:
        with self.get_connection() as conn:
            conn.execute("""
            INSERT OR REPLACE INTO vector_graph_nodes (node_id, label, node_type, text_content, vector_embedding_json, metadata_json, timestamp)
            VALUES (?, ?, ?, ?, ?, ?, ?)
            """, (node_id, label, node_type, text_content, json.dumps(vector_embedding), json.dumps(metadata), timestamp))
            conn.commit()

    # --- Telemetry Logs CRUD ---
    def save_telemetry_log(self, log_id: str, npu_utilization: float, power_watts: float, tops_utilized: float, clock_mhz: int, timestamp: float) -> None:
        with self.get_connection() as conn:
            conn.execute("""
            INSERT INTO telemetry_logs (log_id, npu_utilization, power_watts, tops_utilized, clock_mhz, timestamp)
            VALUES (?, ?, ?, ?, ?, ?)
            """, (log_id, npu_utilization, power_watts, tops_utilized, clock_mhz, timestamp))
            conn.commit()

    def log_hardware_telemetry(self, npu_utilization: float, power_watts: float, tops_utilized: float, clock_mhz: int) -> None:
        """Alias for logging telemetry."""
        log_id = f"log_{int(time.time()*1000)}"
        self.save_telemetry_log(log_id, npu_utilization, power_watts, tops_utilized, clock_mhz, time.time())

    def get_offline_db_summary(self) -> Dict[str, Any]:
        """Returns row counts and metadata summary for offline SQLite database."""
        with self.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("SELECT COUNT(*) FROM agent_memories")
            mem_count = cursor.fetchone()[0]
            cursor.execute("SELECT COUNT(*) FROM consciousness_thoughts")
            thought_count = cursor.fetchone()[0]
            cursor.execute("SELECT COUNT(*) FROM vector_graph_nodes")
            node_count = cursor.fetchone()[0]
            cursor.execute("SELECT COUNT(*) FROM telemetry_logs")
            telemetry_count = cursor.fetchone()[0]

            return {
                "db_path": self.db_path,
                "offline_mode": True,
                "agent_memories_stored": mem_count,
                "consciousness_thoughts_stored": thought_count,
                "vector_graph_nodes_stored": node_count,
                "telemetry_logs_stored": telemetry_count
            }

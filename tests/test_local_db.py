"""
Unit Tests for Embedded Local SQLite Database Engine and Offline Storage.
"""

import os
import shutil
import tempfile
import gc
from ryzen_ai.db.local_db import LocalDatabaseEngine


def test_local_database_initialization():
    tmp_dir = tempfile.mkdtemp()
    try:
        db_file = os.path.join(tmp_dir, "test_evolv3d.db")
        db = LocalDatabaseEngine(db_path=db_file)

        assert os.path.exists(db_file)
        summary = db.get_offline_db_summary()
        assert summary["offline_mode"] is True
        assert summary["agent_memories_stored"] == 0
        db.close()
        gc.collect()
    finally:
        shutil.rmtree(tmp_dir, ignore_errors=True)


def test_local_db_crud_operations():
    tmp_dir = tempfile.mkdtemp()
    try:
        db_file = os.path.join(tmp_dir, "test_crud.db")
        db = LocalDatabaseEngine(db_path=db_file)

        # 1. Save Agent Memory
        db.save_agent_memory(
            record_id="rec_101",
            failing_action="test_action",
            error_type="TestError",
            root_cause="Test Cause",
            solution="Test Solution",
            preventative_rule="Test Rule",
            occurrence_count=1,
            timestamp=1000.0
        )
        memories = db.fetch_all_agent_memories()
        assert len(memories) == 1
        assert memories[0]["failing_action"] == "test_action"

        # 2. Save Consciousness Thought
        db.save_consciousness_thought(
            thought_id="t_101",
            origin_agent_id="test_agent",
            topic="test_topic",
            thought_type="OBSERVATION",
            content="Test Content",
            importance_score=0.9,
            vector_embedding=[0.1] * 16,
            timestamp=1000.0
        )
        thoughts = db.fetch_all_consciousness_thoughts()
        assert len(thoughts) == 1
        assert thoughts[0]["origin_agent_id"] == "test_agent"

        # 3. Log Telemetry
        db.log_hardware_telemetry(npu_utilization=25.0, power_watts=5.0, tops_utilized=12.5, clock_mhz=1000)
        summary = db.get_offline_db_summary()
        assert summary["telemetry_logs_stored"] == 1
        db.close()
        gc.collect()
    finally:
        shutil.rmtree(tmp_dir, ignore_errors=True)

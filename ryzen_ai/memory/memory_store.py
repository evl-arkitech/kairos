"""
Persistent Memory Store for AMD Ryzen AI A2A Agentic Ecosystem.
Implements 4-Step Problem Resolution persistence (Identify, Log, Solve, Commit) and syncs with embedded SQLite DB.
"""

import os
import json
import time
import logging
from typing import Dict, Any, List, Optional
from pydantic import BaseModel, Field

from ryzen_ai.db.local_db import LocalDatabaseEngine

logger = logging.getLogger("ryzen_ai.memory")

MEMORY_FILE = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", "agent_memory.json"))


class ProblemMemoryRecord(BaseModel):
    """Schema for a learned problem & resolution memory entry."""
    record_id: str
    problem_summary: str
    error_type: str
    failing_action: str
    root_cause: str
    solution: str
    preventative_rule: str
    timestamp: float = Field(default_factory=time.time)
    occurrence_count: int = Field(default=1)


class AgentMemoryStore:
    """
    Persistent memory manager for A2A Agents.
    Prevents repeated failures by recording root causes and solutions to disk and local SQLite database.
    """

    def __init__(self, memory_file: str = MEMORY_FILE):
        self.memory_file = memory_file
        self.memories: Dict[str, ProblemMemoryRecord] = {}
        self.db = LocalDatabaseEngine()
        self.load_memory()

    @property
    def failures_history(self) -> List[ProblemMemoryRecord]:
        """Alias returning a list of all recorded memory records."""
        return list(self.memories.values())

    def load_memory(self) -> None:
        """Loads memory records from disk JSON and syncs with SQLite database."""
        if os.path.exists(self.memory_file):
            try:
                with open(self.memory_file, "r", encoding="utf-8") as f:
                    data = json.load(f)
                    if isinstance(data, list):
                        for item in data:
                            if isinstance(item, dict):
                                rec = ProblemMemoryRecord(**item)
                                self.memories[rec.record_id] = rec
                logger.info(f"Loaded {len(self.memories)} learned problem records from agent memory.")
            except Exception as e:
                logger.error(f"Error loading agent memory file: {e}")

        # Sync actual failure memories from Local SQLite DB (ignoring milestone PIPELINE_RECORD entries)
        db_mems = self.db.fetch_all_agent_memories()
        for m in db_mems:
            if m.get("error_type") in ["PIPELINE_RECORD", "SUCCESS", "NONE"]:
                continue
            if m["record_id"] not in self.memories:
                self.memories[m["record_id"]] = ProblemMemoryRecord(
                    record_id=m["record_id"],
                    problem_summary=f"Failure during {m['failing_action']}: {m['root_cause']}",
                    error_type=m["error_type"],
                    failing_action=m["failing_action"],
                    root_cause=m["root_cause"],
                    solution=m["solution"],
                    preventative_rule=m["preventative_rule"],
                    timestamp=m["timestamp"],
                    occurrence_count=m["occurrence_count"]
                )

    def save_memory(self) -> None:
        """Saves memory records to disk JSON file."""
        try:
            os.makedirs(os.path.dirname(self.memory_file), exist_ok=True)
            data = [rec.model_dump() if hasattr(rec, "model_dump") else rec.dict() for rec in self.memories.values()]
            with open(self.memory_file, "w", encoding="utf-8") as f:
                json.dump(data, f, indent=2)
        except Exception as e:
            logger.error(f"Error saving agent memory file: {e}")

    def process_and_commit_failure(
        self,
        failing_action: str,
        error: Exception,
        context: Dict[str, Any],
        proposed_solution: str,
        preventative_rule: str
    ) -> ProblemMemoryRecord:
        """
        4-Step Problem Resolution Loop:
        1. IDENTIFY PROBLEM: Capture failing action & exception type
        2. LOG DIAGNOSTICS: Extract error details & context
        3. FIND SOLUTION: Assign solution strategy
        4. COMMIT TO MEMORY: Persist record to prevent repeat failures
        """
        error_type = type(error).__name__
        root_cause = str(error) or "Unknown Runtime Failure"
        problem_summary = f"Failure during {failing_action}: {root_cause}"

        # Check for existing repeat failure
        for record in self.memories.values():
            if record.failing_action == failing_action and record.error_type == error_type:
                record.occurrence_count += 1
                record.timestamp = time.time()
                record.solution = proposed_solution
                record.preventative_rule = preventative_rule
                self.save_memory()
                self.db.save_agent_memory(
                    record_id=record.record_id,
                    failing_action=record.failing_action,
                    error_type=record.error_type,
                    root_cause=record.root_cause,
                    solution=record.solution,
                    preventative_rule=record.preventative_rule,
                    occurrence_count=record.occurrence_count,
                    timestamp=record.timestamp
                )
                return record

        # Create new memory record
        record_id = f"rec_{int(time.time()*1000)}"
        new_record = ProblemMemoryRecord(
            record_id=record_id,
            problem_summary=problem_summary,
            error_type=error_type,
            failing_action=failing_action,
            root_cause=root_cause,
            solution=proposed_solution,
            preventative_rule=preventative_rule
        )

        self.memories[record_id] = new_record
        
        logger.error(f"\n!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!")
        logger.error(f"  [STEP 1: IDENTIFY PROBLEM] Action: '{failing_action}' | Error: {error_type}")
        logger.error(f"  [STEP 2: LOG DIAGNOSTICS] Root Cause: {root_cause}")
        logger.error(f"  [STEP 3: FIND SOLUTION] Solution Strategy: {proposed_solution}")
        logger.error(f"  [STEP 4: COMMIT TO MEMORY] Rule: {preventative_rule}")
        logger.error(f"!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!\n")

        self.save_memory()
        self.db.save_agent_memory(
            record_id=new_record.record_id,
            failing_action=new_record.failing_action,
            error_type=new_record.error_type,
            root_cause=new_record.root_cause,
            solution=new_record.solution,
            preventative_rule=new_record.preventative_rule,
            occurrence_count=new_record.occurrence_count,
            timestamp=new_record.timestamp
        )

        logger.info(f"Committed {len(self.memories)} learned memories to local SQLite DB & JSON")
        return new_record

    def recall_solution_for_action(self, action: str) -> Optional[ProblemMemoryRecord]:
        """Recalls learned solution and rule if an action previously failed."""
        matching = [
            rec for rec in self.memories.values()
            if rec.failing_action == action and rec.error_type not in ["PIPELINE_RECORD", "SUCCESS", "NONE"]
        ]
        if matching:
            best_match = max(matching, key=lambda r: r.occurrence_count)
            logger.info(f"Memory Recall: Action '{action}' had past failure ({best_match.error_type}). Applying learned solution: {best_match.solution}")
            return best_match
        return None

    # Alias for predictive error model
    check_memory_before_execution = recall_solution_for_action

"""
Ecosystem Cron Scheduler & Autonomous Game Production Engine for AMD Ryzen AI Kairos.
Executes scheduled game development routines at 3AM, 6AM, 9AM, 12PM, 3PM, 6PM, 9PM daily.
Target Desktop Game: 'C:\\Users\\evlga\\Desktop\\The Warehouse Experiment'.
Focus: C++ Native Rebuild, Project Art, PBR Shaders, Game Mechanics, and 3D Scene Building.
Automatically generates Educational Code Teaching Documents after every cron job.
"""

import os
import sys
import time
import logging
from typing import Dict, Any
from datetime import datetime
from pydantic import BaseModel, Field

from ryzen_ai.db.local_db import LocalDatabaseEngine
from ryzen_ai.games.studio_engine import GameStudioEngine
from ryzen_ai.games.godot_to_cpp import GodotToCppTranspilerEngine, TARGET_GAME_DIR
from ryzen_ai.cron.educational_teacher import EcosystemEducationalTeacher

logger = logging.getLogger("ryzen_ai.cron")

# Standard 5-field cron expression for 3am, 6am, 9am, 12pm, 3pm, 6pm, 9pm
ECOSYSTEM_CRON_EXPRESSION = "0 3,6,9,12,15,18,21 * * *"
TARGET_HOURS = [3, 6, 9, 12, 15, 18, 21]


class ProjectExecutionResult(BaseModel):
    """Schema for a game project execution output record."""
    project_name: str
    status: str
    details: Dict[str, Any] = Field(default_factory=dict)
    elapsed_sec: float = Field(default=0.0)


class EcosystemCronScheduler:
    """
    Autonomous Offline Cron Scheduler for EVOLV3D Kairos Ecosystem.
    Target Game Directory: C:\\Users\\evlga\\Desktop\\The Warehouse Experiment.
    Wakes up the multi-agent ecosystem on schedule and builds 3 core game titles natively in C++20:
    1. The Warehouse Experiment (C:\\Users\\evlga\\Desktop\\The Warehouse Experiment - Native C++ Build)
    2. Mimik Zero Trust (Stealth AI mechanics, mimic disguise, cyber neon PBR materials)
    3. Self Evaluation + Upgrade (Cybernetic RPG upgrade mechanics & procedural dungeon scene)
    """

    _instance = None

    def __new__(cls, cron_expression: str = ECOSYSTEM_CRON_EXPRESSION, target_dir: str = TARGET_GAME_DIR):
        if cls._instance is None:
            cls._instance = super(EcosystemCronScheduler, cls).__new__(cls)
            cls._instance.cron_expression = cron_expression
            cls._instance.target_dir = target_dir
            cls._instance.local_db = LocalDatabaseEngine()
            cls._instance.studio_engine = GameStudioEngine()
            cls._instance.transpiler = GodotToCppTranspilerEngine(target_dir=target_dir)
            cls._instance.teacher = EcosystemEducationalTeacher()
            cls._instance.projects = [
                "The Warehouse Experiment",
                "Mimik Zero Trust",
                "Self Evaluation + Upgrade"
            ]
            logger.info(f"⏰ [CRON GAME SCHEDULER] Ecosystem Game Cron Scheduler pointing to '{target_dir}' ('{cron_expression}')")
        return cls._instance

    async def execute_scheduled_wakeup(self, trigger_source: str = "SCHEDULED_CRON") -> Dict[str, Any]:
        """
        Wakes up the local ecosystem and executes C++ game production pipelines for Desktop project:
        Target: C:\\Users\\evlga\\Desktop\\The Warehouse Experiment.
        """
        start_time = time.time()
        now_str = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        logger.info(f"\n" + "="*80)
        logger.info(f"🎮 [GAME CRON WAKEUP] [{now_str}] Waking up Kairos Game Studio for '{self.target_dir}' ({trigger_source})...")
        logger.info(f"="*80)

        # 1. Desktop Game: The Warehouse Experiment (C++ Transpile, Wipe Godot, MSVC Compile)
        warehouse_res = await self._run_desktop_warehouse_experiment_game()

        # 2. Game Title: Mimik Zero Trust
        mimik_res = await self._run_mimik_zero_trust_game()

        # 3. Game Title: Self Evaluation + Upgrade
        self_eval_res = await self._run_self_evaluation_upgrade_game()

        cron_summary = {
            "warehouse_experiment_desktop": warehouse_res,
            "mimik_zero_trust": mimik_res,
            "self_evaluation_upgrade": self_eval_res
        }

        # 4. Generate Educational Code Explanation & Teaching Guide Document
        lesson = self.teacher.generate_lesson_document(cron_summary)
        logger.info(f"🎓 [EDUCATIONAL LESSON GENERATED] '{lesson.title}' -> '{lesson.filepath}'")

        elapsed = time.time() - start_time
        logger.info(f"🎮 [GAME CRON COMPLETED] Compiled Native C++ Game for '{self.target_dir}' in {elapsed:.3f} seconds.")

        # Log wakeup event to Local Offline SQLite Database
        self.local_db.insert_agent_memory(
            agent_id="cron_scheduler",
            action="execute_scheduled_wakeup",
            failing_action=None,
            error_message=None,
            solution=f"Compiled Native C++ game at '{self.target_dir}' at {now_str}",
            preventative_rule=f"Maintain scheduled 3-hour cron game compilation at '{self.target_dir}'."
        )

        return {
            "cron_expression": self.cron_expression,
            "target_dir": self.target_dir,
            "trigger_timestamp": now_str,
            "total_elapsed_sec": elapsed,
            "projects_executed": cron_summary,
            "educational_lesson": {
                "lesson_id": lesson.lesson_id,
                "title": lesson.title,
                "filepath": lesson.filepath
            }
        }

    async def _run_desktop_warehouse_experiment_game(self) -> Dict[str, Any]:
        """Game 1: The Warehouse Experiment at C:\\Users\\evlga\\Desktop\\The Warehouse Experiment."""
        logger.info(f"🎮 [GAME 1/3] Building Native C++ Game at '{self.target_dir}'...")
        start_t = time.time()

        # 1. Transpile any new GDScript files & wipe Godot files
        transpile_res = self.transpiler.transpile_all_gdscripts_in_target_dir()
        wipe_res = self.transpiler.wipe_all_godot_files()

        # 2. Compile real MSVC C++ binary
        cpp_dir = os.path.join(self.target_dir, "cpp_engine")
        if cpp_dir not in sys.path:
            sys.path.insert(0, cpp_dir)
        try:
            from build_game import build_desktop_cpp_game
        except ImportError:
            from cpp_engine.build_game import build_desktop_cpp_game
        build_res = build_desktop_cpp_game(self.target_dir)

        elapsed = time.time() - start_t
        logger.info(f"   --> Desktop C++ Game compiled in {elapsed:.4f}s (Binary: '{build_res.get('binary')}')")
        return {
            "status": "SUCCESS_NATIVE_CPP_COMPILED",
            "game_title": "The Warehouse Experiment",
            "target_dir": self.target_dir,
            "gdscripts_transpiled": transpile_res["transpiled_count"],
            "godot_files_wiped": wipe_res["files_wiped_count"],
            "binary_path": build_res["binary"],
            "binary_size_bytes": build_res["binary_size_bytes"]
        }

    async def _run_mimik_zero_trust_game(self) -> Dict[str, Any]:
        """Game 2: Mimik Zero Trust (Stealth AI Vision Cones, Mimic Disguise, Neon PBR, Skyscraper Level)."""
        logger.info("🎮 [GAME 2/3] Building 'Mimik Zero Trust'...")
        start_t = time.time()

        mechanic = self.studio_engine.generate_game_mechanic("MimikStealthController", "Mimik Zero Trust")
        pbr_mat = self.studio_engine.synthesize_pbr_material("Dark_Glass_PBR", "STEALTH_NEON")
        scene = self.studio_engine.build_scene_environment("Cyber_Skyscraper_Penthouse", "Mimik Zero Trust")

        elapsed = time.time() - start_t
        return {
            "status": "SUCCESS",
            "game_title": "Mimik Zero Trust",
            "mechanic_built": mechanic.mechanic_name,
            "pbr_material": pbr_mat.material_name,
            "scene_built": scene.scene_name,
            "object_count": scene.object_count
        }

    async def _run_self_evaluation_upgrade_game(self) -> Dict[str, Any]:
        """Game 3: Self Evaluation + Upgrade (Cybernetic Skill Tree, Plasma PBR, Procedural Dungeon)."""
        logger.info("🎮 [GAME 3/3] Building 'Self Evaluation + Upgrade'...")
        start_t = time.time()

        mechanic = self.studio_engine.generate_game_mechanic("CyberneticUpgradeTree", "Self Evaluation + Upgrade")
        pbr_mat = self.studio_engine.synthesize_pbr_material("Plasma_Wall_PBR", "CYBERNETIC")
        scene = self.studio_engine.build_scene_environment("Core_Reactor_Dungeon_Room_12", "Self Evaluation + Upgrade")

        elapsed = time.time() - start_t
        return {
            "status": "SUCCESS",
            "game_title": "Self Evaluation + Upgrade",
            "mechanic_built": mechanic.mechanic_name,
            "pbr_material": pbr_mat.material_name,
            "scene_built": scene.scene_name,
            "object_count": scene.object_count
        }

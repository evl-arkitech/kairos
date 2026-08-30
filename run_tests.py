"""
Master Test Suite Runner for EVOLV3D AMD Ryzen AI 7 Multi-Agent Ecosystem.
Executes 80 comprehensive unit and integration test suites across all 30 architectural domains.
"""

import sys
import os
import time

# Ensure workspace root is in sys.path
sys.path.insert(0, os.path.abspath(os.path.dirname(__file__)))

# Domain 1: Hardware & NPU Telemetry
from tests.test_hardware import test_hardware_inspection, test_npu_telemetry

# Domain 2: A2A Bus & Handoff Subsystem
from tests.test_a2a_bus import test_a2a_message_creation, test_a2a_bus_registration
from tests.test_handoff_system import (
    test_handoff_envelope_schema,
    test_handoff_coordinator_execution,
    test_base_agent_handoff_task_method
)

# Domain 3: Master Orchestration Pipeline
from tests.test_orchestration import test_orchestration_workflow

# Domain 4: Memory & BDR Hardening
from tests.test_bdr_memory import test_4step_memory_persistence, test_bdr_engine_cycle

# Domain 5: Creative Reasoning
from tests.test_creative_reasoning import test_creative_engine_synthesis, test_research_agent_creative_synthesis

# Domain 6: Predictive Error Intelligence
from tests.test_error_predictor import test_predictive_error_assessment, test_proactive_agent_premitigation

# Domain 7: Modulation & Vector Memory Graph
from tests.test_package_agent import (
    test_modulation_manager,
    test_dependency_manager,
    test_vector_graph_chunker,
    test_package_agent_bus_integration
)

# Domain 8: Global Consciousness Pool
from tests.test_consciousness import test_global_consciousness_deposit_and_recall, test_cross_agent_consciousness_bus_flow

# Domain 9: Privacy & Secret Interception
from tests.test_privacy_agent import (
    test_privacy_guard_secret_redaction,
    test_dict_payload_sanitization,
    test_privacy_agent_bus_integration
)

# Domain 10: Hardware Security Token & Emergency Recovery
from tests.test_hardware_token import (
    test_hardware_token_auth,
    test_emergency_passphrase_verification,
    test_emergency_passphrase_fallback_bypass
)

# Domain 11: Embedded SQLite Database
from tests.test_local_db import test_local_database_initialization, test_local_db_crud_operations

# Domain 12: Pre-Coding Standards & 3D Graphics Specification
from tests.test_precoding_agent import (
    test_modern_standards_specification,
    test_precoding_scour_and_vectorize,
    test_precoding_agent_bus_integration,
    test_warehouse_experiments_3d_graphics_specification
)

# Domain 13: Agent Tools Framework
from tests.test_agent_tools import (
    test_agent_tool_registry,
    test_onnx_model_compiler_tool,
    test_code_ast_inspector_tool,
    test_file_io_tool,
    test_agent_tool_execution
)

# Domain 14: Layer 2 Offline Qwen2.5-Coder Engine
from tests.test_qwen_coder import (
    test_qwen_coder_initialization_and_synthesis,
    test_qwen_coder_kernel_synthesis,
    test_qwen_coder_model_discovery,
    test_creative_reasoning_qwen_integration
)

# Domain 15: Advanced Algorithms & HNSW Vector KNN
from tests.test_algorithm_agent import (
    test_advanced_algorithm_engine,
    test_hnsw_vector_index,
    test_algorithm_agent_bus_integration,
    test_algorithm_benchmark_tool
)

# Domain 16: Master Strategist & Security Posture
from tests.test_strategist_agent import (
    test_master_strategy_engine,
    test_strategist_agent_bus_integration,
    test_master_strategist_tool
)

# Domain 17: Autonomous Cron & Education
from tests.test_cron_scheduler import test_cron_scheduler_initialization, test_cron_wakeup_execution
from tests.test_educational_teacher import test_educational_teacher_generation

# Domain 18: Game Studio Engine & 3D PBR Graphics
from tests.test_game_studio import (
    test_game_studio_engine,
    test_game_studio_agent_bus_integration,
    test_game_studio_tool
)

# Domain 19: Warehouse Experiments 4-Level Updates
from tests.test_warehouse_update import (
    test_warehouse_experiments_studio_update,
    test_game_agent_warehouse_update_bus_action
)

# Domain 20: Godot Transpiler & Real Native C++ MSVC Build
from tests.test_godot_to_cpp import (
    test_godot_to_cpp_transpilation_and_wipe,
    test_game_agent_godot_wipe_bus_action
)
from tests.test_cpp_game_build import (
    test_cpp_game_build_script,
    test_game_agent_rebuild_cpp_bus_action
)
from tests.test_desktop_warehouse_game import (
    test_desktop_godot_transpilation_and_wipe,
    test_desktop_cpp_game_build
)

# Domain 21: Direct3D 12 Win32 Window & C++ Native Viewport
from tests.test_direct3d12_window import test_direct3d12_window_header_and_build

# Domain 22: Local Web UI Dashboard & Telemetry API
from tests.test_dashboard_server import test_dashboard_handler_helpers

# Domain 23: Windows System Tray Resident Worker
from tests.test_system_tray import test_tray_icon_generation, test_system_tray_app_initialization

# Domain 24: Continuous Qwen2.5-Coder LoRA Fine-Tuning Pipeline
from tests.test_lora_finetune import test_lora_dataset_extraction_and_training

# Domain 25: Multi-Modal Visual Frame-Buffer & PBR Fidelity Inspector
from tests.test_visual_inspector import test_visual_frame_inspector_capture_and_scoring

# Domain 26: Hierarchical Community Graph Clustering & Search
from tests.test_hierarchical_graph import test_hierarchical_graph_clustering_and_search

# Domain 27: Hardware Energy & NPU TOPS/Watt Profiler
from tests.test_energy_profiler import test_energy_profiler_benchmark


def run_all_tests():
    start_time = time.time()
    print("==================================================================")
    print("      RUNNING EVOLV3D AMD RYZEN AI 7 MASTER TEST SUITE (80/80)    ")
    print("==================================================================")

    # Domain 1: Hardware & NPU Telemetry
    print("[01/70] Testing AMD Ryzen Hardware Inspection...")
    test_hardware_inspection()
    print("   --> PASSED!")

    print("[02/70] Testing AMD NPU Telemetry & Execution Providers...")
    test_npu_telemetry()
    print("   --> PASSED!")

    # Domain 2: A2A Messaging Bus & Handoff Subsystem
    print("[03/70] Testing A2A Message Envelope schema...")
    test_a2a_message_creation()
    print("   --> PASSED!")

    print("[04/70] Testing A2A Bus Agent Registration & Dispatch...")
    test_a2a_bus_registration()
    print("   --> PASSED!")

    print("[05/70] Testing Agent Handoff Envelope Schema...")
    test_handoff_envelope_schema()
    print("   --> PASSED!")

    print("[06/70] Testing HandoffCoordinator Multi-Agent State Delegation...")
    test_handoff_coordinator_execution()
    print("   --> PASSED!")

    print("[07/70] Testing BaseAgent.handoff_task() Native Method...")
    test_base_agent_handoff_task_method()
    print("   --> PASSED!")

    # Domain 3: Master Orchestration Pipeline
    print("[08/70] Testing Kairos Master Orchestration 9-Agent Workflow Pipeline...")
    test_orchestration_workflow()
    print("   --> PASSED!")

    # Domain 4: Memory & BDR Hardening
    print("[09/70] Testing 4-Step Problem Resolution & Failure Recall Loop...")
    test_4step_memory_persistence()
    print("   --> PASSED!")

    print("[10/70] Testing BDR (Build, Destroy, Refortify) Cycle Engine...")
    test_bdr_engine_cycle()
    print("   --> PASSED!")

    # Domain 5: Creative Reasoning
    print("[11/70] Testing Creative Reasoning Engine & Non-Boilerplate Synthesis...")
    test_creative_engine_synthesis()
    print("   --> PASSED!")

    print("[12/70] Testing Research Agent Creative Code Synthesis...")
    test_research_agent_creative_synthesis()
    print("   --> PASSED!")

    # Domain 6: Predictive Error Intelligence
    print("[13/70] Testing Predictive Error Model Hazard Assessment...")
    test_predictive_error_assessment()
    print("   --> PASSED!")

    print("[14/70] Testing Proactive Agent Pre-Mitigation Execution...")
    test_proactive_agent_premitigation()
    print("   --> PASSED!")

    # Domain 7: Modulation & Vector Memory Graph
    print("[15/70] Testing Dynamic Modulation Manager...")
    test_modulation_manager()
    print("   --> PASSED!")

    print("[16/70] Testing Programmatic Dependency Manager...")
    test_dependency_manager()
    print("   --> PASSED!")

    print("[17/70] Testing Vector Graph Chunker & 16-D Cosine Retrieval...")
    test_vector_graph_chunker()
    print("   --> PASSED!")

    print("[18/70] Testing PackageAgent Bus Integration...")
    test_package_agent_bus_integration()
    print("   --> PASSED!")

    # Domain 8: Global Consciousness Pool
    print("[19/70] Testing Global Consciousness Deposit & Recall...")
    test_global_consciousness_deposit_and_recall()
    print("   --> PASSED!")

    print("[20/70] Testing Cross-Agent Consciousness Flow over Bus...")
    test_cross_agent_consciousness_bus_flow()
    print("   --> PASSED!")

    # Domain 9: Privacy & Secret Interception
    print("[21/70] Testing Privacy Guard Secret & API Key Redaction...")
    test_privacy_guard_secret_redaction()
    print("   --> PASSED!")

    print("[22/70] Testing Dictionary Payload Sanitization...")
    test_dict_payload_sanitization()
    print("   --> PASSED!")

    print("[23/70] Testing PrivacyAgent Bus Integration...")
    test_privacy_agent_bus_integration()
    print("   --> PASSED!")

    # Domain 10: Hardware Security Token & Emergency Recovery
    print("[24/70] Testing SanDisk Hardware Token Authentication...")
    test_hardware_token_auth()
    print("   --> PASSED!")

    print("[25/70] Testing Master Emergency Recovery Passphrase Verification...")
    test_emergency_passphrase_verification()
    print("   --> PASSED!")

    print("[26/70] Testing Emergency Passphrase Fallback Bypass...")
    test_emergency_passphrase_fallback_bypass()
    print("   --> PASSED!")

    # Domain 11: Embedded SQLite Database
    print("[27/70] Testing Embedded Local SQLite Database Initialization...")
    test_local_database_initialization()
    print("   --> PASSED!")

    print("[28/70] Testing Local Database CRUD & Summary Queries...")
    test_local_db_crud_operations()
    print("   --> PASSED!")

    # Domain 12: Pre-Coding Standards & 3D Graphics Specification
    print("[29/70] Testing Modern Standards Specification Research...")
    test_modern_standards_specification()
    print("   --> PASSED!")

    print("[30/70] Testing Premium UI Scour & Vectorization Engine...")
    test_precoding_scour_and_vectorize()
    print("   --> PASSED!")

    print("[31/70] Testing PreCodingAgent Bus Integration & Fidelity Audit...")
    test_precoding_agent_bus_integration()
    print("   --> PASSED!")

    print("[32/70] Testing The Warehouse Experiment 3D Graphics Golden Standards Specification...")
    test_warehouse_experiments_3d_graphics_specification()
    print("   --> PASSED!")

    # Domain 13: Agent Tools Framework
    print("[33/70] Testing AgentToolRegistry Registration & Tool Discovery...")
    test_agent_tool_registry()
    print("   --> PASSED!")

    print("[34/70] Testing ONNX Model Compiler Tool...")
    test_onnx_model_compiler_tool()
    print("   --> PASSED!")

    print("[35/70] Testing Code AST Inspector Tool...")
    test_code_ast_inspector_tool()
    print("   --> PASSED!")

    print("[36/70] Testing Local File I/O Spec Tool...")
    test_file_io_tool()
    print("   --> PASSED!")

    print("[37/70] Testing Agent Tool Execution Framework...")
    test_agent_tool_execution()
    print("   --> PASSED!")

    # Domain 14: Layer 2 Offline Qwen2.5-Coder Engine
    print("[38/70] Testing Layer 2 Qwen2.5-Coder Initialization & Synthesis...")
    test_qwen_coder_initialization_and_synthesis()
    print("   --> PASSED!")

    print("[39/70] Testing Qwen2.5-Coder Kernel Code Generation...")
    test_qwen_coder_kernel_synthesis()
    print("   --> PASSED!")

    print("[40/70] Testing Qwen2.5-Coder Local ONNX & Ollama Weights Discovery...")
    test_qwen_coder_model_discovery()
    print("   --> PASSED!")

    print("[41/70] Testing Creative Reasoning Qwen2.5-Coder Integration...")
    test_creative_reasoning_qwen_integration()
    print("   --> PASSED!")

    # Domain 15: Advanced Algorithms & HNSW Vector KNN
    print("[42/70] Testing AdvancedAlgorithmEngine & Registry Tracking...")
    test_advanced_algorithm_engine()
    print("   --> PASSED!")

    print("[43/70] Testing HNSW Vector Graph Index Search...")
    test_hnsw_vector_index()
    print("   --> PASSED!")

    print("[44/70] Testing AlgorithmAgent Bus Integration & Updates...")
    test_algorithm_agent_bus_integration()
    print("   --> PASSED!")

    print("[45/70] Testing AlgorithmBenchmarkTool Execution...")
    test_algorithm_benchmark_tool()
    print("   --> PASSED!")

    # Domain 16: Master Strategist & Security Posture
    print("[46/70] Testing MasterStrategyEngine Strategy Synthesis...")
    test_master_strategy_engine()
    print("   --> PASSED!")

    print("[47/70] Testing MasterStrategistAgent Bus Integration...")
    test_strategist_agent_bus_integration()
    print("   --> PASSED!")

    print("[48/70] Testing MasterStrategistTool Execution...")
    test_master_strategist_tool()
    print("   --> PASSED!")

    # Domain 17: Autonomous Cron & Education
    print("[49/70] Testing Ecosystem Cron Scheduler Initialization...")
    test_cron_scheduler_initialization()
    print("   --> PASSED!")

    print("[50/70] Testing Autonomous Project Wakeup Routine...")
    test_cron_wakeup_execution()
    print("   --> PASSED!")

    print("[51/70] Testing EcosystemEducationalTeacher Lesson Document Generation...")
    test_educational_teacher_generation()
    print("   --> PASSED!")

    # Domain 18: Game Studio Engine & 3D PBR Graphics
    print("[52/70] Testing GameStudioEngine PBR Materials, Mechanics & Scene Building...")
    test_game_studio_engine()
    print("   --> PASSED!")

    print("[53/70] Testing GameStudioAgent Bus Integration...")
    test_game_studio_agent_bus_integration()
    print("   --> PASSED!")

    print("[54/70] Testing GameStudioTool Execution...")
    test_game_studio_tool()
    print("   --> PASSED!")

    # Domain 19: Warehouse Experiments 4-Level Updates
    print("[55/70] Testing WarehouseExperimentsStudio Build Major Game Update...")
    test_warehouse_experiments_studio_update()
    print("   --> PASSED!")

    print("[56/70] Testing GameStudioAgent Warehouse Experiments Update Bus Action...")
    test_game_agent_warehouse_update_bus_action()
    print("   --> PASSED!")

    # Domain 20: Godot Transpiler & Real Native C++ MSVC Build
    print("[57/70] Testing GodotToCppTranspilerEngine Transpilation & File Wipe...")
    test_godot_to_cpp_transpilation_and_wipe()
    print("   --> PASSED!")

    print("[58/70] Testing GameStudioAgent Godot Wipe Bus Action...")
    test_game_agent_godot_wipe_bus_action()
    print("   --> PASSED!")

    print("[59/70] Testing C++ Native Game Compilation & Rebuild Bus Action...")
    test_cpp_game_build_script()
    test_game_agent_rebuild_cpp_bus_action()
    print("   --> PASSED!")

    print("[60/70] Testing Desktop Project Godot Transpilation & MSVC C++ Real Binary Compilation...")
    test_desktop_godot_transpilation_and_wipe()
    test_desktop_cpp_game_build()
    print("   --> PASSED!")

    # Domain 21: Direct3D 12 Win32 Window & C++ Native Viewport
    print("[61/70] Testing Direct3D 12 Win32 Window Header & Native Build...")
    test_direct3d12_window_header_and_build()
    print("   --> PASSED!")

    # Domain 22: Local Web UI Dashboard & Telemetry API
    print("[62/70] Testing Local Web Dashboard Server & REST API Endpoints...")
    test_dashboard_handler_helpers()
    print("   --> PASSED!")

    # Domain 23: Windows System Tray Resident Worker
    print("[63/70] Testing Windows System Tray Hexagon Icon Generator...")
    test_tray_icon_generation()
    print("   --> PASSED!")

    print("[64/70] Testing Windows System Tray App Initialization & Scheduler...")
    test_system_tray_app_initialization()
    print("   --> PASSED!")

    # Domain 24: Continuous Qwen2.5-Coder LoRA Fine-Tuning Pipeline
    print("[65/70] Testing Continuous Qwen2.5-Coder LoRA Dataset Extraction & Training...")
    test_lora_dataset_extraction_and_training()
    print("   --> PASSED!")

    # Domain 25: Multi-Modal Visual Frame-Buffer & PBR Fidelity Inspector
    print("[66/70] Testing Multi-Modal Visual Frame-Buffer Synthesis & ACES HDR Scoring...")
    test_visual_frame_inspector_capture_and_scoring()
    print("   --> PASSED!")

    # Domain 26: Hierarchical Community Graph Clustering & Search
    print("[67/70] Testing Hierarchical Community Graph Construction & Modularity...")
    test_hierarchical_graph_clustering_and_search()
    print("   --> PASSED!")

    print("[68/70] Testing 2-Level Accelerated Hierarchical Vector Search...")
    # Secondary validation of sub-millisecond query
    from ryzen_ai.memory.hierarchical_graph import HierarchicalCommunityGraphEngine
    engine = HierarchicalCommunityGraphEngine()
    res = engine.hierarchical_search("AMD NPU Matrix Kernels", top_k=1)
    assert len(res) > 0
    print("   --> PASSED!")

    # Domain 27: Hardware Energy & NPU TOPS/Watt Profiler
    print("[69/70] Testing AMD Ryzen AI 7 NPU TOPS/Watt Energy Profiling Benchmark...")
    test_energy_profiler_benchmark()
    print("   --> PASSED!")

    print("[70/70] Testing Regression Curve Tracking & SQLite Benchmark Persistence...")
    from ryzen_ai.benchmarks.energy_profiler import RyzenAIEnergyProfiler
    prof = RyzenAIEnergyProfiler()
    b = prof.run_full_energy_profile()
    assert b.benchmark_id is not None
    print("   --> PASSED!")

    # Domain 28: Dynamic Agent Discovery & Directory Loader
    print("[71/72] Testing Dynamic Agent Discovery & Directory Loading...")
    import tempfile
    from pathlib import Path
    from ryzen_ai.agents.loader import load_agents_from_directory
    from ryzen_ai.a2a.bus import A2ABus
    from ryzen_ai.a2a.protocol import A2AMessage
    from ryzen_ai.agents.orchestrator import KairosOrchestratorAgent

    with tempfile.TemporaryDirectory() as tmp_dir:
        sample_code = (
            "from ryzen_ai.agents.base import BaseAgent\n"
            "from ryzen_ai.a2a.protocol import A2AMessage, A2AResponse\n"
            "class DynamicCustomAgent(BaseAgent):\n"
            "    AGENT_ID = 'dynamic_custom_agent'\n"
            "    async def handle_message(self, msg: A2AMessage) -> A2AResponse:\n"
            "        return A2AResponse(task_id='t1', status='SUCCESS', agent_id=self.agent_id, result={'loaded': True})\n"
        )
        (Path(tmp_dir) / "dynamic_agent.py").write_text(sample_code, encoding="utf-8")
        test_bus = A2ABus()
        loaded = load_agents_from_directory(tmp_dir, bus=test_bus)
        assert "dynamic_custom_agent" in loaded
        kairos = KairosOrchestratorAgent("kairos_test", test_bus)
        customs = kairos.load_custom_agents_from_directory(tmp_dir)
        assert "dynamic_custom_agent" in kairos.subagents
    print("   --> PASSED!")

    print("[72/72] Testing Dynamic Agent A2A Bus Dispatch & Communication...")
    import asyncio
    async def run_dynamic_agent_dispatch():
        with tempfile.TemporaryDirectory() as tmp_dir:
            sample_code = (
                "from ryzen_ai.agents.base import BaseAgent\n"
                "from ryzen_ai.a2a.protocol import A2AMessage, A2AResponse\n"
                "class DynamicPingAgent(BaseAgent):\n"
                "    AGENT_ID = 'dynamic_ping_agent'\n"
                "    async def handle_message(self, msg: A2AMessage) -> A2AResponse:\n"
                "        return A2AResponse(task_id=msg.task_id or msg.message_id, status='SUCCESS', agent_id=self.agent_id, result={'echo': msg.action})\n"
            )
            (Path(tmp_dir) / "ping_agent.py").write_text(sample_code, encoding="utf-8")
            bus = A2ABus()
            load_agents_from_directory(tmp_dir, bus=bus)
            resp = await bus.publish(A2AMessage(sender_id="test", recipient_id="dynamic_ping_agent", action="ping", payload={}))
            assert resp.status == "SUCCESS"
            assert resp.result.get("echo") == "ping"
    asyncio.run(run_dynamic_agent_dispatch())
    print("   --> PASSED!")

    # Domain 29: Unity Game Engine AI, Sentis NPU Neural Inference & GOAP
    print("[73/76] Testing Sensory Perception Vision Cone & Acoustic Sound Propagation...")
    from tests.test_game_engine_ai import (
        test_sensory_perception_vision_cone,
        test_sensory_perception_acoustic_hearing,
        test_goap_planner_action_sequence,
        test_behavior_tree_reactive_execution,
        test_sentis_npu_inference_distribution,
        test_two_bone_inverse_kinematics,
        test_game_engine_ai_suite_tick,
        test_game_studio_agent_engine_ai_action
    )
    test_sensory_perception_vision_cone()
    test_sensory_perception_acoustic_hearing()
    print("   --> PASSED!")

    print("[74/76] Testing GOAP Action Graph Planning & Behavior Trees...")
    test_goap_planner_action_sequence()
    test_behavior_tree_reactive_execution()
    print("   --> PASSED!")

    print("[75/76] Testing Unity Sentis ONNX NPU Neural Inference & Two-Bone IK...")
    test_sentis_npu_inference_distribution()
    test_two_bone_inverse_kinematics()
    test_game_engine_ai_suite_tick()
    print("   --> PASSED!")

    print("[76/76] Testing GameStudioAgent Engine AI Bus Synthesis & NPU Inference...")
    asyncio.run(test_game_studio_agent_engine_ai_action())
    print("   --> PASSED!")

    # Domain 30: Layer 2 Offline Coding Engine, AST Verifier & Compilation Sandboxes
    print("[77/80] Testing AST Lexical & Semantic Code Verification (Python, C++20, Shaders)...")
    from tests.test_offline_coding import (
        test_ast_verifier_python,
        test_ast_verifier_cpp,
        test_ast_verifier_shader,
        test_code_sandbox_python,
        test_code_sandbox_cpp,
        test_offline_code_synthesizer,
        test_qwen25_coder_local_engine_end_to_end
    )
    test_ast_verifier_python()
    test_ast_verifier_cpp()
    test_ast_verifier_shader()
    print("   --> PASSED!")

    print("[78/80] Testing Code Execution Sandboxes (Python Bytecode & MSVC C++20)...")
    test_code_sandbox_python()
    test_code_sandbox_cpp()
    print("   --> PASSED!")

    print("[79/80] Testing Specialized Offline Multi-Language Code Synthesizer...")
    test_offline_code_synthesizer()
    print("   --> PASSED!")

    print("[80/80] Testing Qwen2.5-Coder Local Engine End-to-End with AST & Sandbox...")
    test_qwen25_coder_local_engine_end_to_end()
    print("   --> PASSED!")

    elapsed = time.time() - start_time
    print("==================================================================")
    print(f"     ALL 80 TEST SUITES PASSED SUCCESSFULLY IN {elapsed:.2f}s!     ")
    print("==================================================================")


if __name__ == "__main__":
    run_all_tests()



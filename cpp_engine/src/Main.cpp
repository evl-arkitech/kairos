/**
 * EVOLV3D C++ Native Game Executable Main Entry Point
 * Complete rebuild of The Warehouse Experiments in Pure C++20
 * Features Unity-grade Game Engine AI (Sentis ONNX NPU Inference, GOAP Planning, Sensory Perception)
 * Supports both Real-Time Win32 Direct3D 12 60 FPS Viewport & Headless Simulation
 */

#include "../include/Engine.hpp"
#include "../include/PlayerController.hpp"
#include "../include/LevelLoader.hpp"
#include "../include/PBRRenderer.hpp"
#include "../include/AudioEngine.hpp"
#include "../include/Direct3D12Window.hpp"
#include "../include/GameEngineAI.hpp"
#include "../include/SentisNPUInference.hpp"

#include <iostream>
#include <memory>
#include <string>

int main(int argc, char* argv[]) {
    bool launch_window = false;
    for (int i = 1; i < argc; ++i) {
        std::string arg = argv[i];
        if (arg == "--window" || arg == "-w") {
            launch_window = true;
        }
    }

    std::cout << "=========================================================" << std::endl;
    std::cout << "  EVOLV3D NATIVE C++20 GAME ENGINE - THE WAREHOUSE EXPERIMENTS" << std::endl;
    std::cout << "=========================================================" << std::endl;

    // 1. Initialize Engine Loop
    EVOLV3D::Engine engine;

    // 2. Initialize Player Controller & IK Rigging
    auto player = std::make_shared<EVOLV3D::PlayerController>(101, "DrMayaVance");
    engine.add_entity(player);

    // 3. Load Level Progression (Levels 1-4)
    EVOLV3D::LevelLoader level_loader;
    level_loader.load_level(1); // Sub-Level 4 Loading Dock
    level_loader.load_level(2); // Quantum Resonator Core
    level_loader.load_level(3); // AI Core Containment Vault
    level_loader.load_level(4); // Surface Extraction Sector

    // 4. Render PBR Surface Pass
    EVOLV3D::PBRRenderer pbr_renderer;
    EVOLV3D::MaterialPBR steel_mat{"Corrugated_Steel_PBR", 0.25f, 0.90f, "#4A4E51", "#00F0FF", 0.95f, "textures/Steel_Albedo_4K.png", "textures/Steel_Normal_4K.png", "textures/Steel_RMA_4K.png"};
    pbr_renderer.render_pbr_mesh("Warehouse_Cargo_Crate_A", steel_mat);

    // 5. Play Audio Voice Script Dialogue
    EVOLV3D::AudioEngine audio_engine;
    audio_engine.play_dialogue("VO_MAYA_001");
    audio_engine.play_dialogue("VO_ARK9_001");

    // 6. Initialize Game Engine AI: Unity Sentis ONNX NPU Inference & GOAP Tactical Controller
    std::cout << "\n[GAME ENGINE AI] Initializing Unity Sentis NPU Inference & GOAP Planner..." << std::endl;
    EVOLV3D::MannequinTacticalAIController mannequin_ai;
    EVOLV3D::SentisNPUInferenceEngineCPP sentis_npu;

    EVOLV3D::SentisTensor16D sensory_tensor;
    sensory_tensor.data[0] = 0.24f;  // Normalized distance
    sensory_tensor.data[1] = 1.0f;   // Player visible
    sensory_tensor.data[3] = 0.85f;  // Suspicion meter
    sensory_tensor.data[12] = 0.92f; // Proximity threshold

    auto sentis_res = sentis_npu.ExecuteFrameSlicedInference(sensory_tensor);
    std::cout << "[SENTIS NPU AI] Tactical Model: '" << sentis_npu.model_name 
              << "' | Action: " << sentis_res.predicted_action 
              << " (" << (int)(sentis_res.confidence * 100) << "% confidence in " 
              << sentis_res.latency_ms << "ms)" << std::endl;

    // Run GOAP Tactical Update
    EVOLV3D::Vector3 npc_pos = {0.0f, 0.0f, 15.0f};
    EVOLV3D::Vector3 player_pos = {player->position.x, player->position.y, player->position.z};
    mannequin_ai.UpdateTick(npc_pos, player_pos, 0.45f, false, 0.0166f);
    std::cout << "[GOAP AI STATE] Alert State: " << mannequin_ai.blackboard.alert_state 
              << " | Suspicion: " << (int)(mannequin_ai.blackboard.suspicion_level * 100) << "%" << std::endl;

    // 7. Run 60 FPS Engine Step Simulation
    std::cout << "\n[C++ ENGINE LOOP] Simulating 60 FPS Fixed Delta-Time Physics Frame..." << std::endl;
    for (int frame = 1; frame <= 3; ++frame) {
        float delta_time = 0.0166f; // 60 FPS (16.6ms)
        engine.run_frame(delta_time);
        std::cout << "  -> Frame " << frame << " Completed | Player Pos: (" 
                  << player->position.x << ", " << player->position.y << ", " << player->position.z << ")" << std::endl;
    }

    // 8. If Interactive Window Requested, Launch Real-Time Direct3D 12 / OpenGL Viewport
    if (launch_window) {
        HINSTANCE hInstance = GetModuleHandle(NULL);
        EVOLV3D::Direct3D12Window window(1280, 720);
        if (window.initialize(hInstance, SW_SHOW)) {
            std::cout << "\n>>> [REAL-TIME 3D VIEWPORT ACTIVE] Starting 60 FPS Render Loop..." << std::endl;
            window.run_loop();
        }
    }

    std::cout << "=========================================================" << std::endl;
    std::cout << "  NATIVE C++20 GAME REBUILD COMPLETED SUCCESSFULLY!" << std::endl;
    std::cout << "=========================================================" << std::endl;

    return 0;
}

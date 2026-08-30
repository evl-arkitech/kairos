/**
 * EVOLV3D C++ Native Level Loader for Levels 1-4
 */

#pragma once

#include "Engine.hpp"
#include <iostream>
#include <vector>
#include <string>

namespace EVOLV3D {

struct LevelData {
    int level_id;
    std::string level_name;
    std::string theme;
    int object_count;
    std::vector<std::string> mechanics;
};

class LevelLoader {
private:
    std::vector<LevelData> levels;

public:
    LevelLoader() {
        levels.push_back({1, "Sub-Level 4 Loading Dock", "INDUSTRIAL_CARGO_BAY", 168, {"Gravity Beam", "Crate Stacking"}});
        levels.push_back({2, "Quantum Resonator Core", "HIGH_TECH_RESEARCH_LAB", 210, {"Laser Prism Alignment", "Time-Dilation Field"}});
        levels.push_back({3, "Sub-Zero Cryo Storage", "FROZEN_EXPERIMENTAL_VAULT", 195, {"Ice Friction Sliding", "Thermal Barrier"}});
        levels.push_back({4, "Top Secret Assembly Line", "AUTOMATED_FACTORY_CORE", 264, {"Conveyor Belt Wall-Running", "Spatial Portals"}});
    }

    void load_level(int level_id) {
        for (const auto& lvl : levels) {
            if (lvl.level_id == level_id) {
                std::cout << "[C++ LEVEL LOADER] Loaded Level " << lvl.level_id << ": '" 
                          << lvl.level_name << "' (" << lvl.object_count << " objects)" << std::endl;
                return;
            }
        }
        std::cout << "[C++ LEVEL LOADER] Level ID " << level_id << " not found!" << std::endl;
    }

    const std::vector<LevelData>& get_all_levels() const { return levels; }
};

} // namespace EVOLV3D

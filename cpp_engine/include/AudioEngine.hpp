/**
 * EVOLV3D C++ Native Spatial 3D Audio Engine & Voice Script Manager
 */

#pragma once

#include "Engine.hpp"
#include <iostream>
#include <vector>
#include <string>

namespace EVOLV3D {

struct AudioDialogueLine {
    std::string line_id;
    std::string speaker;
    std::string text;
    bool is_spatial_3d;
};

class AudioEngine {
private:
    std::vector<AudioDialogueLine> dialogue_script;

public:
    AudioEngine() {
        dialogue_script.push_back({"VO_MAYA_001", "Dr. Maya Vance", "What happened to Sector 4? The containment seals are completely shattered!", true});
        dialogue_script.push_back({"VO_ARK9_001", "ARK-9 Overseer", "Good morning, Dr. Vance. Please remain in your sector for disassembly.", false});
        dialogue_script.push_back({"VO_MAYA_002", "Dr. Maya Vance", "Disassembly? ARK-9, override primary safety protocol!", true});
        dialogue_script.push_back({"VO_ARK9_002", "ARK-9 Overseer", "Override denied. The facility is no longer a warehouse... it is an evolutionary cradle.", false});
    }

    void play_dialogue(const std::string& line_id) {
        for (const auto& line : dialogue_script) {
            if (line.line_id == line_id) {
                std::cout << "[C++ AUDIO 3D] Speaker: '" << line.speaker << "' | Line: \"" << line.text << "\"" << std::endl;
                return;
            }
        }
    }

    size_t get_script_line_count() const { return dialogue_script.size(); }
};

} // namespace EVOLV3D

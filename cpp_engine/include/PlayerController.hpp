/**
 * EVOLV3D Native C++20 Player Controller & IK Rigging (Converted from GDScript)
 */

#pragma once

#include "Engine.hpp"

namespace EVOLV3D {

class PlayerController : public Entity {
public:
    float walk_speed{4.5f};
    float sprint_speed{8.5f};
    float slide_speed{12.0f};
    bool is_crouching{false};
    bool is_wall_running{false};
    bool ik_feet_snapping{true};

    PlayerController(uint32_t id, const std::string& name = "MayaVancePlayer")
        : Entity(id, name) {}

    void update(float delta_time) override {
        // C++ 6-DOF Movement update logic
        position = position + Vector3{0.0f, 0.0f, walk_speed * delta_time};
    }

    void trigger_slide() {
        is_crouching = true;
        // Slide impulse calculations in C++
    }

    void render() override {
        // Direct3D 12 Mesh Render Call for Player Rig
    }
};

} // namespace EVOLV3D

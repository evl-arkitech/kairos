/**
 * EVOLV3D Native C++20 Lifelike Skeletal Motion Animation Engine & Locomotion Blend Tree
 * Target Project: C:\Users\evlga\Desktop\The Warehouse Experiment
 */

#pragma once

#include "Engine.hpp"
#include "CharacterRigging.hpp"
#include <iostream>
#include <vector>
#include <string>
#include <cmath>

namespace EVOLV3D {

enum class LocomotionState {
    IDLE,
    WALK,
    JOG,
    SPRINT,
    CROUCH_SLIDE,
    WALL_RUN,
    MANTLE_VAULT
};

struct AnimationClip {
    std::string clip_name;
    float duration_sec;
    float frame_rate;
    bool loop;
    bool uses_root_motion;
};

struct BlendSpace2D {
    float move_speed; // 0.0 to 12.0 m/s
    float strafe_angle; // -180 to 180 degrees
    float weight_idle;
    float weight_walk;
    float weight_sprint;
};

class LifelikeAnimationEngine {
private:
    LocomotionState current_state{LocomotionState::IDLE};
    BlendSpace2D blend_space{0.0f, 0.0f, 1.0f, 0.0f, 0.0f};
    float current_gait_speed{0.0f};
    float inertialization_timer{0.0f};

public:
    LifelikeAnimationEngine() {
        std::cout << "[C++ ANIMATION ENGINE] Initialized Procedural Motion Blend Trees & Inertialization." << std::endl;
    }

    void update_locomotion(float target_speed, float strafe_angle, bool is_sliding, float delta_time) {
        // 1. Smooth Gait Acceleration & Deceleration (Inertia Smoothing)
        float accel_rate = 12.0f;
        current_gait_speed += (target_speed - current_gait_speed) * std::min(1.0f, accel_rate * delta_time);

        // 2. Evaluate Locomotion State
        if (is_sliding) {
            current_state = LocomotionState::CROUCH_SLIDE;
        } else if (current_gait_speed > 6.0f) {
            current_state = LocomotionState::SPRINT;
        } else if (current_gait_speed > 1.5f) {
            current_state = LocomotionState::WALK;
        } else {
            current_state = LocomotionState::IDLE;
        }

        // 3. Compute 2D Locomotion Blend Weights
        blend_space.move_speed = current_gait_speed;
        blend_space.strafe_angle = strafe_angle;
        
        if (current_gait_speed <= 0.1f) {
            blend_space.weight_idle = 1.0f;
            blend_space.weight_walk = 0.0f;
            blend_space.weight_sprint = 0.0f;
        } else if (current_gait_speed <= 4.5f) {
            float t = current_gait_speed / 4.5f;
            blend_space.weight_idle = 1.0f - t;
            blend_space.weight_walk = t;
            blend_space.weight_sprint = 0.0f;
        } else {
            float t = std::min(1.0f, (current_gait_speed - 4.5f) / 4.0f);
            blend_space.weight_idle = 0.0f;
            blend_space.weight_walk = 1.0f - t;
            blend_space.weight_sprint = t;
        }
    }

    void apply_inverse_kinematics(CharacterMeshProfile& rig, float ground_offset_left, float ground_offset_right) {
        if (!rig.is_ik_rigged) return;

        // Two-Bone Foot IK Grounding
        for (auto& joint : rig.skeleton_hierarchy) {
            if (joint.name == "LeftFoot") {
                joint.current_animated_position.y += ground_offset_left;
            } else if (joint.name == "RightFoot") {
                joint.current_animated_position.y += ground_offset_right;
            }
        }
    }

    void print_animation_telemetry() const {
        std::string state_str = "IDLE";
        if (current_state == LocomotionState::WALK) state_str = "WALK";
        if (current_state == LocomotionState::SPRINT) state_str = "SPRINT";
        if (current_state == LocomotionState::CROUCH_SLIDE) state_str = "CROUCH_SLIDE";

        std::cout << "[C++ ANIMATION TICK] State: " << state_str 
                  << " | Speed: " << current_gait_speed << " m/s"
                  << " | Blend Weights -> Idle: " << blend_space.weight_idle 
                  << ", Walk: " << blend_space.weight_walk 
                  << ", Sprint: " << blend_space.weight_sprint << std::endl;
    }
};

} // namespace EVOLV3D

/**
 * EVOLV3D NATIVE C++20 GAME ENGINE AI ARCHITECTURE
 * Researched & Synthesized from Unity Game Engine AI, GOAP, Behavior Trees & Sensory Perception.
 * Target: The Warehouse Experiment & Desktop C++ MSVC Build.
 */

#pragma once

#ifndef NOMINMAX
#define NOMINMAX
#endif

#ifdef min
#undef min
#endif
#ifdef max
#undef max
#endif

#include "Engine.hpp"
#include <string>
#include <vector>
#include <unordered_map>
#include <cmath>
#include <iostream>
#include <algorithm>
#include <memory>

namespace EVOLV3D {

// =====================================================================
// 1. Blackboard State Memory
// =====================================================================

struct BlackboardMemory {
    bool player_visible = false;
    float player_distance = 999.0f;
    Vector3 player_position = {0.0f, 0.0f, 0.0f};
    Vector3 last_known_pos = {0.0f, 0.0f, 0.0f};
    float suspicion_level = 0.0f; // 0.0 to 1.0
    float player_noise = 0.0f;
    bool in_player_los = false;
    std::string alert_state = "IDLE";
    std::unordered_map<std::string, float> custom_floats;
    std::unordered_map<std::string, bool> custom_bools;
};

// =====================================================================
// 2. Sensory Perception (Vision Cone & Acoustic Raycast)
// =====================================================================

class SensoryPerceptionEngine {
public:
    float fov_degrees;
    float cos_half_fov;
    float max_view_dist;
    float hearing_range;

    SensoryPerceptionEngine(float fov = 110.0f, float view_dist = 25.0f, float hear_dist = 18.0f)
        : fov_degrees(fov), max_view_dist(view_dist), hearing_range(hear_dist) {
        float rad = (fov * 3.14159265f / 180.0f) * 0.5f;
        cos_half_fov = std::cos(rad);
    }

    bool CheckVision(const Vector3& npc_pos, const Vector3& npc_forward, const Vector3& target_pos, float& out_confidence) {
        float dx = target_pos.x - npc_pos.x;
        float dy = target_pos.y - npc_pos.y;
        float dz = target_pos.z - npc_pos.z;
        float dist = std::sqrt(dx * dx + dy * dy + dz * dz);

        if (dist > max_view_dist || dist < 1e-4f) {
            out_confidence = 0.0f;
            return false;
        }

        // Normalize
        float inv_dist = 1.0f / dist;
        float dir_x = dx * inv_dist;
        float dir_y = dy * inv_dist;
        float dir_z = dz * inv_dist;

        // Dot product with forward vector
        float dot = npc_forward.x * dir_x + npc_forward.y * dir_y + npc_forward.z * dir_z;

        if (dot >= cos_half_fov) {
            float angle_score = (dot - cos_half_fov) / (1.0f - cos_half_fov);
            float dist_score = 1.0f - (dist / max_view_dist);
            float raw_conf = 0.5f * angle_score + 0.5f * dist_score;
            out_confidence = (raw_conf < 0.0f) ? 0.0f : ((raw_conf > 1.0f) ? 1.0f : raw_conf);
            return true;
        }

        out_confidence = 0.0f;
        return false;
    }

    bool CheckHearing(const Vector3& npc_pos, const Vector3& noise_pos, float intensity, float& out_volume) {
        float dx = noise_pos.x - npc_pos.x;
        float dy = noise_pos.y - npc_pos.y;
        float dz = noise_pos.z - npc_pos.z;
        float dist = std::sqrt(dx * dx + dy * dy + dz * dz);

        if (dist > hearing_range) {
            out_volume = 0.0f;
            return false;
        }

        // Inverse-square attenuation
        out_volume = intensity / (1.0f + (dist * 0.25f) * (dist * 0.25f));
        return out_volume > 0.15f;
    }
};

// =====================================================================
// 3. Goal-Oriented Action Planning (GOAP) Actions
// =====================================================================

struct GOAPActionCPP {
    std::string name;
    float cost;
    std::unordered_map<std::string, bool> preconditions;
    std::unordered_map<std::string, bool> effects;

    bool IsValid(const std::unordered_map<std::string, bool>& state) const {
        for (const auto& [k, v] : preconditions) {
            auto it = state.find(k);
            if (it == state.end() || it->second != v) return false;
        }
        return true;
    }

    void Apply(std::unordered_map<std::string, bool>& state) const {
        for (const auto& [k, v] : effects) {
            state[k] = v;
        }
    }
};

class GOAPPlannerCPP {
public:
    std::vector<GOAPActionCPP> available_actions;

    GOAPPlannerCPP() {
        // Mannequin Horror GOAP Actions
        GOAPActionCPP patrol{"PatrolSector", 1.0f, {{"alert_idle", true}}, {{"patrol_done", true}}};
        GOAPActionCPP investigate{"InvestigateAudio", 2.0f, {{"player_seen", false}}, {{"investigating", true}}};
        GOAPActionCPP freeze_seen{"FreezeMannequinPose", 0.5f, {{"player_seen", true}}, {{"frozen_in_sight", true}}};
        GOAPActionCPP stalk_unseen{"StalkPlayerBehind", 1.5f, {{"player_seen", true}, {"frozen_in_sight", true}}, {{"in_attack_range", true}}};
        GOAPActionCPP lethal_strike{"LethalAmbush", 3.0f, {{"in_attack_range", true}}, {{"player_eliminated", true}}};

        available_actions = {patrol, investigate, freeze_seen, stalk_unseen, lethal_strike};
    }

    std::vector<std::string> PlanGoal(
        const std::unordered_map<std::string, bool>& current_state,
        const std::unordered_map<std::string, bool>& goal_state
    ) {
        std::vector<std::string> plan;
        auto simulated_state = current_state;

        // Greedy heuristic forward plan search
        for (int step = 0; step < 8; ++step) {
            bool goal_reached = true;
            for (const auto& [gk, gv] : goal_state) {
                if (simulated_state[gk] != gv) {
                    goal_reached = false;
                    break;
                }
            }
            if (goal_reached) break;

            bool action_found = false;
            for (const auto& act : available_actions) {
                if (act.IsValid(simulated_state)) {
                    act.Apply(simulated_state);
                    plan.push_back(act.name);
                    action_found = true;
                    break;
                }
            }
            if (!action_found) break;
        }

        if (plan.empty()) plan.push_back("StandbyPassive");
        return plan;
    }
};

// =====================================================================
// 4. Mannequin Horror Tactical AI Controller
// =====================================================================

class MannequinTacticalAIController {
public:
    BlackboardMemory blackboard;
    SensoryPerceptionEngine perception;
    GOAPPlannerCPP planner;
    Vector3 forward_dir = {0.0f, 0.0f, 1.0f};

    MannequinTacticalAIController() : perception(110.0f, 25.0f, 18.0f) {}

    void UpdateTick(const Vector3& npc_pos, const Vector3& player_pos, float player_noise, bool player_looking_at_npc, float delta_time) {
        float vision_conf = 0.0f;
        float heard_vol = 0.0f;

        bool can_see = perception.CheckVision(npc_pos, forward_dir, player_pos, vision_conf);
        bool can_hear = perception.CheckHearing(npc_pos, player_pos, player_noise, heard_vol);

        blackboard.player_visible = can_see;
        blackboard.in_player_los = player_looking_at_npc;

        float dx = player_pos.x - npc_pos.x;
        float dy = player_pos.y - npc_pos.y;
        float dz = player_pos.z - npc_pos.z;
        blackboard.player_distance = std::sqrt(dx * dx + dy * dy + dz * dz);

        if (can_see) {
            float next_susp = blackboard.suspicion_level + 0.35f * delta_time;
            blackboard.suspicion_level = (next_susp > 1.0f) ? 1.0f : next_susp;
            blackboard.last_known_pos = player_pos;
        } else if (can_hear) {
            float next_susp = blackboard.suspicion_level + 0.20f * delta_time;
            blackboard.suspicion_level = (next_susp > 1.0f) ? 1.0f : next_susp;
        } else {
            float next_susp = blackboard.suspicion_level - 0.08f * delta_time;
            blackboard.suspicion_level = (next_susp < 0.0f) ? 0.0f : next_susp;
        }

        // Determine Tactical State
        if (can_see && player_looking_at_npc) {
            blackboard.alert_state = "FROZEN_MANNEQUIN";
        } else if (can_see && !player_looking_at_npc && blackboard.player_distance < 6.0f) {
            blackboard.alert_state = "STALKING_PURSUIT";
        } else if (can_hear) {
            blackboard.alert_state = "INVESTIGATING_SOUND";
        } else {
            blackboard.alert_state = "IDLE_PATROL";
        }
    }
};

} // namespace EVOLV3D

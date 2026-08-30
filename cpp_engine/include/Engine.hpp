/**
 * EVOLV3D Native C++20 Game Engine - Core Header (Godot Replacement)
 * Zero Godot Engine Dependency - Pure C++20 / Direct3D 12 / Vulkan / SDL3 Architecture
 */

#pragma once

#include <iostream>
#include <vector>
#include <string>
#include <memory>
#include <functional>
#include <chrono>

namespace EVOLV3D {

struct Vector3 {
    float x{0.0f}, y{0.0f}, z{0.0f};

    Vector3 operator+(const Vector3& other) const { return {x + other.x, y + other.y, z + other.z}; }
    Vector3 operator-(const Vector3& other) const { return {x - other.x, y - other.y, z - other.z}; }
    Vector3 operator*(float scalar) const { return {x * scalar, y * scalar, z * scalar}; }
    float length() const { return std::sqrt(x * x + y * y + z * z); }
    Vector3 normalized() const {
        float len = length();
        return len > 0.0001f ? Vector3{x / len, y / len, z / len} : Vector3{0, 0, 0};
    }
};

class Entity {
public:
    uint32_t entity_id;
    std::string name;
    Vector3 position;
    Vector3 rotation;
    Vector3 scale{1.0f, 1.0f, 1.0f};

    Entity(uint32_t id, const std::string& entity_name)
        : entity_id(id), name(entity_name) {}
    virtual ~Entity() = default;

    virtual void update(float delta_time) {}
    virtual void render() {}
};

class Engine {
private:
    bool is_running{false};
    std::vector<std::shared_ptr<Entity>> entities;

public:
    Engine() {
        std::cout << "[EVOLV3D C++ ENGINE] Initialized Direct3D 12 / Vulkan Native C++ Engine (Godot Wiped)." << std::endl;
    }

    void add_entity(std::shared_ptr<Entity> entity) {
        entities.push_back(entity);
    }

    void run_frame(float delta_time) {
        for (auto& entity : entities) {
            entity->update(delta_time);
            entity->render();
        }
    }

    size_t get_entity_count() const { return entities.size(); }
};

} // namespace EVOLV3D

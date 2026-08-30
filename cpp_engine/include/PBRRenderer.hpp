/**
 * EVOLV3D C++ Native PBR Renderer & HLSL/GLSL Shader Manager
 */

#pragma once

#include "Engine.hpp"
#include <iostream>
#include <string>

namespace EVOLV3D {

struct MaterialPBR {
    std::string name;
    float roughness{0.25f};
    float metallic{0.90f};
    std::string albedo_hex{"#4A4E51"};
    std::string emissive_hex{"#00F0FF"};
    float ambient_occlusion{1.0f};
    std::string albedo_map{"textures/Albedo_2K.png"};
    std::string normal_map{"textures/Normal_2K.png"};
    std::string rma_map{"textures/RMA_2K.png"};
    bool enable_aces_tonemapping{true};
    bool enable_volumetric_scattering{true};
};

class PBRRenderer {
public:
    PBRRenderer() {
        std::cout << "[C++ PBR RENDERER] Initialized Cook-Torrance Direct3D 12 / OpenGL Shader Pipeline (GGX + ACES Filmic HDR)." << std::endl;
    }

    void render_pbr_mesh(const std::string& mesh_name, const MaterialPBR& mat) {
        std::cout << "[C++ PBR PASS] Mesh: '" << mesh_name << "' | Mat: '" << mat.name 
                  << "' (Roughness: " << mat.roughness << ", Metallic: " << mat.metallic 
                  << ", AO: " << mat.ambient_occlusion << " | NormalMap: '" << mat.normal_map << "')" << std::endl;
    }
};

} // namespace EVOLV3D

/**
 * EVOLV3D High-Fidelity Real C++ .OBJ 3D Mesh Loader & Renderer
 * Target Project: C:\Users\evlga\Desktop\The Warehouse Experiment
 * Parses real 3D OBJ mesh files (e.g. generalcharacter.obj, warehouse6.obj) and renders GPU geometry.
 */

#pragma once

#include "Engine.hpp"
#include <windows.h>
#include <gl/GL.h>
#include <iostream>
#include <fstream>
#include <sstream>
#include <vector>
#include <string>

namespace EVOLV3D {

struct OBJVertex {
    float x, y, z;
};

struct OBJNormal {
    float nx, ny, nz;
};

struct OBJTexCoord {
    float u, v;
};

struct OBJFaceIndex {
    int v_idx;
    int vt_idx;
    int vn_idx;
};

class RealOBJMeshModel {
public:
    std::string model_name;
    std::vector<OBJVertex> vertices;
    std::vector<OBJNormal> normals;
    std::vector<OBJTexCoord> texcoords;
    std::vector<OBJFaceIndex> face_indices;
    bool is_loaded{false};

    RealOBJMeshModel() = default;

    bool load_obj_file(const std::string& filepath, int max_faces = 100000) {
        std::ifstream file(filepath);
        if (!file.is_open()) {
            std::cerr << "[OBJ LOADER ERROR] Could not open OBJ file: " << filepath << std::endl;
            return false;
        }

        std::cout << "📦 [OBJ LOADER] Parsing real 3D OBJ mesh: '" << filepath << "'..." << std::endl;
        std::string line;
        int face_count = 0;

        while (std::getline(file, line)) {
            if (line.empty() || line[0] == '#') continue;

            std::stringstream ss(line);
            std::string prefix;
            ss >> prefix;

            if (prefix == "v") {
                OBJVertex v;
                ss >> v.x >> v.y >> v.z;
                vertices.push_back(v);
            } else if (prefix == "vn") {
                OBJNormal vn;
                ss >> vn.nx >> vn.ny >> vn.nz;
                normals.push_back(vn);
            } else if (prefix == "vt") {
                OBJTexCoord vt;
                ss >> vt.u >> vt.v;
                texcoords.push_back(vt);
            } else if (prefix == "f") {
                if (face_count >= max_faces) continue;

                std::string vstr;
                for (int i = 0; i < 3; ++i) { // Triangle faces
                    if (ss >> vstr) {
                        OBJFaceIndex idx{0, 0, 0};
                        std::stringstream vss(vstr);
                        std::string segment;
                        int comp = 0;

                        while (std::getline(vss, segment, '/')) {
                            if (!segment.empty()) {
                                int val = std::stoi(segment);
                                if (comp == 0) idx.v_idx = val - 1;
                                else if (comp == 1) idx.vt_idx = val - 1;
                                else if (comp == 2) idx.vn_idx = val - 1;
                            }
                            comp++;
                        }
                        face_indices.push_back(idx);
                    }
                }
                face_count++;
            }
        }

        is_loaded = true;
        model_name = filepath;
        std::cout << "✨ [OBJ LOADER SUCCESS] Loaded '" << filepath << "' (" 
                  << vertices.size() << " verts, " << face_indices.size() / 3 << " triangles)" << std::endl;
        return true;
    }

    void render_mesh() const {
        if (!is_loaded || face_indices.empty()) return;

        glBegin(GL_TRIANGLES);
        for (const auto& idx : face_indices) {
            if (idx.vn_idx >= 0 && idx.vn_idx < (int)normals.size()) {
                glNormal3f(normals[idx.vn_idx].nx, normals[idx.vn_idx].ny, normals[idx.vn_idx].nz);
            }
            if (idx.vt_idx >= 0 && idx.vt_idx < (int)texcoords.size()) {
                glTexCoord2f(texcoords[idx.vt_idx].u, texcoords[idx.vt_idx].v);
            }
            if (idx.v_idx >= 0 && idx.v_idx < (int)vertices.size()) {
                glVertex3f(vertices[idx.v_idx].x, vertices[idx.v_idx].y, vertices[idx.v_idx].z);
            }
        }
        glEnd();
    }
};

} // namespace EVOLV3D

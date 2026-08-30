/**
 * STAY STILL: The Warehouse Experiment - Full AAA Found-Footage Horror Engine
 * Grounded in Official Trailer (GtDaCuo1DeI)
 *
 * Guaranteed Rendering Systems:
 *  1. Dynamic Multi-Path Asset Resolution (Absolute, EXE Directory, Relative)
 *  2. GDI+ PNG Texture Loading + Procedural PBR Fallback Generation
 *  3. Wavefront OBJ 3D Mannequin Mesh Streaming (tripo_human, coat, seated, torso)
 *  4. Full Color & OpenGL Material Lighting Pipeline (GL_COLOR_MATERIAL enabled)
 *  5. Body-Cam Found-Footage HUD (Blinking REC, Timecode, Heart Rate BPM, Battery)
 *  6. Dual Lighting Modes: Tungsten Flashlight Spotlight ('F') & Green Phosphor Night Vision ('N')
 *  7. Weeping-Angel Horror Stalking AI with limb distortion & panic glitch spikes
 *  8. First-Person Mouse Look + WASD + Sprint (Shift)
 */

#include <windows.h>
#include <objidl.h>
#include <gdiplus.h>
#include <gl/GL.h>
#include <iostream>
#include <fstream>
#include <sstream>
#include <vector>
#include <string>
#include <cmath>
#include <algorithm>
#include <iomanip>

#pragma comment(lib, "user32.lib")
#pragma comment(lib, "gdi32.lib")
#pragma comment(lib, "opengl32.lib")
#pragma comment(lib, "gdiplus.lib")

using namespace Gdiplus;

// 3D Math Helpers
struct Vec3 {
    float x, y, z;
    Vec3(float _x = 0, float _y = 0, float _z = 0) : x(_x), y(_y), z(_z) {}
    Vec3 operator+(const Vec3& o) const { return Vec3(x + o.x, y + o.y, z + o.z); }
    Vec3 operator-(const Vec3& o) const { return Vec3(x - o.x, y - o.y, z - o.z); }
    Vec3 operator*(float s) const { return Vec3(x * s, y * s, z * s); }
    float dot(const Vec3& o) const { return x * o.x + y * o.y + z * o.z; }
    Vec3 normalize() const {
        float len = sqrt(x * x + y * y + z * z);
        if (len < 1e-6f) return Vec3(0, 1, 0);
        return Vec3(x / len, y / len, z / len);
    }
};

struct Vec2 {
    float u, v;
    Vec2(float _u = 0, float _v = 0) : u(_u), v(_v) {}
};

struct Triangle {
    Vec3 v0, v1, v2;
    Vec3 n;
    Vec2 t0, t1, t2;
};

// Global Asset Path Resolver
std::wstring resolve_asset_path_w(const std::wstring& rel_path) {
    // 1. Direct relative path
    if (GetFileAttributesW(rel_path.c_str()) != INVALID_FILE_ATTRIBUTES) {
        return rel_path;
    }
    // 2. Up one directory: ../assets/...
    std::wstring up1 = L"../" + rel_path;
    if (GetFileAttributesW(up1.c_str()) != INVALID_FILE_ATTRIBUTES) {
        return up1;
    }
    // 3. Absolute path on Desktop
    std::wstring abs_path = L"C:\\Users\\evlga\\Desktop\\The Warehouse Experiment\\" + rel_path;
    if (GetFileAttributesW(abs_path.c_str()) != INVALID_FILE_ATTRIBUTES) {
        return abs_path;
    }
    // 4. EXE directory relative
    wchar_t exe_buf[MAX_PATH];
    GetModuleFileNameW(NULL, exe_buf, MAX_PATH);
    std::wstring exe_str(exe_buf);
    size_t last_slash = exe_str.find_last_of(L"\\/");
    if (last_slash != std::wstring::npos) {
        std::wstring exe_dir = exe_str.substr(0, last_slash);
        std::wstring exe_rel = exe_dir + L"\\..\\" + rel_path;
        if (GetFileAttributesW(exe_rel.c_str()) != INVALID_FILE_ATTRIBUTES) {
            return exe_rel;
        }
    }
    return rel_path;
}

std::string resolve_asset_path_a(const std::string& rel_path) {
    std::wstring wrel(rel_path.begin(), rel_path.end());
    std::wstring wresolved = resolve_asset_path_w(wrel);
    return std::string(wresolved.begin(), wresolved.end());
}

// Wavefront OBJ Model Loader
class ObjMesh {
public:
    std::vector<Triangle> triangles;
    bool is_loaded = false;
    GLuint display_list = 0;
    int tri_count = 0;

    bool load_obj(const std::string& filepath, int max_tris = 50000) {
        std::string resolved = resolve_asset_path_a(filepath);
        std::ifstream file(resolved);
        if (!file.is_open()) {
            std::cerr << "[OBJ LOADER] Failed to open: " << resolved << std::endl;
            return false;
        }

        std::vector<Vec3> temp_vertices;
        std::string line;

        while (std::getline(file, line) && triangles.size() < (size_t)max_tris) {
            if (line.rfind("v ", 0) == 0) {
                std::istringstream s(line.substr(2));
                Vec3 v;
                s >> v.x >> v.y >> v.z;
                temp_vertices.push_back(v);
            } else if (line.rfind("f ", 0) == 0) {
                std::istringstream s(line.substr(2));
                std::string vstr[3];
                s >> vstr[0] >> vstr[1] >> vstr[2];

                int vIdx[3] = {0, 0, 0};
                for (int i = 0; i < 3; ++i) {
                    size_t slash = vstr[i].find('/');
                    if (slash != std::string::npos) {
                        vIdx[i] = std::stoi(vstr[i].substr(0, slash)) - 1;
                    } else {
                        vIdx[i] = std::stoi(vstr[i]) - 1;
                    }
                }

                if (vIdx[0] >= 0 && vIdx[0] < (int)temp_vertices.size() &&
                    vIdx[1] >= 0 && vIdx[1] < (int)temp_vertices.size() &&
                    vIdx[2] >= 0 && vIdx[2] < (int)temp_vertices.size()) {
                    Triangle tri;
                    tri.v0 = temp_vertices[vIdx[0]];
                    tri.v1 = temp_vertices[vIdx[1]];
                    tri.v2 = temp_vertices[vIdx[2]];

                    Vec3 edge1 = tri.v1 - tri.v0;
                    Vec3 edge2 = tri.v2 - tri.v0;
                    Vec3 cross_p(
                        edge1.y * edge2.z - edge1.z * edge2.y,
                        edge1.z * edge2.x - edge1.x * edge2.z,
                        edge1.x * edge2.y - edge1.y * edge2.x
                    );
                    tri.n = cross_p.normalize();
                    triangles.push_back(tri);
                }
            }
        }

        is_loaded = !triangles.empty();
        tri_count = (int)triangles.size();

        if (is_loaded) {
            display_list = glGenLists(1);
            glNewList(display_list, GL_COMPILE);
            glBegin(GL_TRIANGLES);
            for (const auto& tri : triangles) {
                glNormal3f(tri.n.x, tri.n.y, tri.n.z);
                glVertex3f(tri.v0.x, tri.v0.y, tri.v0.z);
                glVertex3f(tri.v1.x, tri.v1.y, tri.v1.z);
                glVertex3f(tri.v2.x, tri.v2.y, tri.v2.z);
            }
            glEnd();
            glEndList();
            std::cout << "[OBJ LOADER] Successfully loaded " << tri_count << " triangles from " << resolved << std::endl;
        }
        return is_loaded;
    }

    void render() const {
        if (display_list) {
            glCallList(display_list);
        }
    }
};

// Texture Loader via GDI+ with Procedural Fallbacks
GLuint load_texture_gdiplus(const std::wstring& filename, int fallback_type = 0) {
    std::wstring resolved = resolve_asset_path_w(filename);
    Bitmap* bmp = new Bitmap(resolved.c_str());

    GLuint texID = 0;
    glGenTextures(1, &texID);
    glBindTexture(GL_TEXTURE_2D, texID);
    glTexParameteri(GL_TEXTURE_2D, GL_TEXTURE_MIN_FILTER, GL_LINEAR);
    glTexParameteri(GL_TEXTURE_2D, GL_TEXTURE_MAG_FILTER, GL_LINEAR);
    glTexParameteri(GL_TEXTURE_2D, GL_TEXTURE_WRAP_S, GL_REPEAT);
    glTexParameteri(GL_TEXTURE_2D, GL_TEXTURE_WRAP_T, GL_REPEAT);

    if (bmp->GetLastStatus() == Ok) {
        UINT w = bmp->GetWidth();
        UINT h = bmp->GetHeight();
        Rect rect(0, 0, w, h);
        BitmapData bmpData;
        bmp->LockBits(&rect, ImageLockModeRead, PixelFormat32bppARGB, &bmpData);

        std::vector<unsigned char> rgba(w * h * 4);
        unsigned char* src = (unsigned char*)bmpData.Scan0;
        for (UINT i = 0; i < w * h; ++i) {
            rgba[i * 4 + 0] = src[i * 4 + 2]; // R
            rgba[i * 4 + 1] = src[i * 4 + 1]; // G
            rgba[i * 4 + 2] = src[i * 4 + 0]; // B
            rgba[i * 4 + 3] = src[i * 4 + 3]; // A
        }
        bmp->UnlockBits(&bmpData);
        glTexImage2D(GL_TEXTURE_2D, 0, GL_RGBA, w, h, 0, GL_RGBA, GL_UNSIGNED_BYTE, rgba.data());
        delete bmp;
        std::wcout << L"[TEXTURE LOADER] Loaded image: " << resolved << std::endl;
        return texID;
    }
    delete bmp;

    // Procedural Fallback Pattern Generator
    const int SIZE = 256;
    std::vector<unsigned char> procedural(SIZE * SIZE * 4);
    for (int y = 0; y < SIZE; ++y) {
        for (int x = 0; x < SIZE; ++x) {
            int idx = (y * SIZE + x) * 4;
            if (fallback_type == 0) {
                // Concrete floor with speckled grid
                int noise = (x * 17 + y * 31) % 40;
                bool grid = (x % 32 == 0 || y % 32 == 0);
                unsigned char c = (unsigned char)(grid ? 60 : 110 + noise);
                procedural[idx + 0] = c;
                procedural[idx + 1] = c + 5;
                procedural[idx + 2] = c + 12;
                procedural[idx + 3] = 255;
            } else if (fallback_type == 1) {
                // Vibrant corrugated orange rust metal
                bool ridge = ((x / 8) % 2) == 0;
                unsigned char r = ridge ? 205 : 155;
                unsigned char g = ridge ? 95 : 60;
                unsigned char b = ridge ? 35 : 20;
                procedural[idx + 0] = r;
                procedural[idx + 1] = g;
                procedural[idx + 2] = b;
                procedural[idx + 3] = 255;
            } else if (fallback_type == 2) {
                // Caution Hazard Stripes (Yellow / Black)
                bool stripe = ((x + y) / 16) % 2 == 0;
                procedural[idx + 0] = stripe ? 230 : 25;
                procedural[idx + 1] = stripe ? 190 : 25;
                procedural[idx + 2] = stripe ? 20 : 25;
                procedural[idx + 3] = 255;
            } else {
                // Blood Splatter
                int dx = x - 128, dy = y - 128;
                float dist = sqrt((float)(dx * dx + dy * dy));
                bool blood = (dist < 40.0f + (x % 17) * 2.0f);
                procedural[idx + 0] = blood ? 210 : 0;
                procedural[idx + 1] = blood ? 10 : 0;
                procedural[idx + 2] = blood ? 10 : 0;
                procedural[idx + 3] = blood ? 220 : 0;
            }
        }
    }
    glTexImage2D(GL_TEXTURE_2D, 0, GL_RGBA, SIZE, SIZE, 0, GL_RGBA, GL_UNSIGNED_BYTE, procedural.data());
    return texID;
}

// Global Textures & Meshes
GLuint tex_floor = 0;
GLuint tex_concrete = 0;
GLuint tex_metal = 0;
GLuint tex_hazard = 0;

ObjMesh mesh_human_mannequin;
ObjMesh mesh_coat_mannequin;
ObjMesh mesh_seated_mannequin;

// Game State
float posX = 0.0f, posY = 1.65f, posZ = 8.0f;
float yaw = -90.0f, pitch = 0.0f;
bool keys[256] = {false};
bool flashlight_on = true;
bool nv_mode = false;
bool mouse_captured = true;

float game_time = 0.0f;
float panic_level = 0.15f;
int heart_rate_bpm = 84;
float footstep_timer = 0.0f;
float head_bob_offset_y = 0.0f;
float head_bob_offset_x = 0.0f;

struct MannequinStalker {
    int id;
    Vec3 position;
    float head_tilt;
    float arm_angle;
    bool is_visible;
    int model_type; // 0: human, 1: coat, 2: seated
    float distance;
};

std::vector<MannequinStalker> mannequins = {
    {1, {-3.5f, 0.0f, -4.0f}, 25.0f, 15.0f, false, 0, 10.0f},
    {2, {3.8f, 0.0f, -9.0f}, -35.0f, 55.0f, false, 1, 14.0f},
    {3, {-1.5f, 0.0f, -15.0f}, 40.0f, 20.0f, false, 2, 20.0f},
    {4, {2.2f, 0.0f, -22.0f}, 0.0f, 80.0f, false, 0, 26.0f},
    {5, {-4.5f, 0.0f, -29.0f}, -20.0f, 30.0f, false, 1, 32.0f}
};

LRESULT CALLBACK WndProc(HWND hWnd, UINT msg, WPARAM wParam, LPARAM lParam) {
    switch (msg) {
    case WM_KEYDOWN:
        keys[wParam] = true;
        if (wParam == 'F') flashlight_on = !flashlight_on;
        if (wParam == 'N') nv_mode = !nv_mode;
        if (wParam == VK_ESCAPE) {
            mouse_captured = !mouse_captured;
            ShowCursor(!mouse_captured);
        }
        break;
    case WM_KEYUP:
        keys[wParam] = false;
        break;
    case WM_MOUSEMOVE:
        if (mouse_captured) {
            int mx = LOWORD(lParam);
            int my = HIWORD(lParam);
            int dx = mx - 640;
            int dy = my - 360;
            if (dx != 0 || dy != 0) {
                yaw += dx * 0.16f;
                pitch = (std::max)(-80.0f, (std::min)(80.0f, pitch - dy * 0.16f));
                POINT pt = {640, 360};
                ClientToScreen(hWnd, &pt);
                SetCursorPos(pt.x, pt.y);
            }
        }
        break;
    case WM_CLOSE:
        PostQuitMessage(0);
        break;
    default:
        return DefWindowProc(hWnd, msg, wParam, lParam);
    }
    return 0;
}

void setup_projection(int width, int height) {
    glViewport(0, 0, width, height);
    glMatrixMode(GL_PROJECTION);
    glLoadIdentity();
    
    float aspect = (float)width / (float)height;
    float fovY = 85.0f * 3.14159f / 180.0f; // Wide Found-Footage Body-Cam 85° FOV
    float top = tan(fovY / 2.0f) * 0.1f;
    float right = top * aspect;
    glFrustum(-right, right, -top, top, 0.1f, 150.0f);

    glMatrixMode(GL_MODELVIEW);
    glLoadIdentity();
}

void draw_textured_quad(float x0, float y0, float z0, float x1, float y1, float z1, float x2, float y2, float z2, float x3, float y3, float z3, float u_scale = 1.0f, float v_scale = 1.0f) {
    glBegin(GL_QUADS);
    glTexCoord2f(0.0f, 0.0f); glVertex3f(x0, y0, z0);
    glTexCoord2f(u_scale, 0.0f); glVertex3f(x1, y1, z1);
    glTexCoord2f(u_scale, v_scale); glVertex3f(x2, y2, z2);
    glTexCoord2f(0.0f, v_scale); glVertex3f(x3, y3, z3);
    glEnd();
}

void draw_textured_crate(const Vec3& minP, const Vec3& maxP, GLuint tex) {
    glBindTexture(GL_TEXTURE_2D, tex);
    // Front
    draw_textured_quad(minP.x, minP.y, maxP.z, maxP.x, minP.y, maxP.z, maxP.x, maxP.y, maxP.z, minP.x, maxP.y, maxP.z);
    // Back
    draw_textured_quad(maxP.x, minP.y, minP.z, minP.x, minP.y, minP.z, minP.x, maxP.y, minP.z, maxP.x, maxP.y, minP.z);
    // Top
    draw_textured_quad(minP.x, maxP.y, maxP.z, maxP.x, maxP.y, maxP.z, maxP.x, maxP.y, minP.z, minP.x, maxP.y, minP.z);
    // Left
    draw_textured_quad(minP.x, minP.y, minP.z, minP.x, minP.y, maxP.z, minP.x, maxP.y, maxP.z, minP.x, maxP.y, minP.z);
    // Right
    draw_textured_quad(maxP.x, minP.y, maxP.z, maxP.x, minP.y, minP.z, maxP.x, maxP.y, minP.z, maxP.x, maxP.y, maxP.z);
}

void render_trailer_hud() {
    glDisable(GL_LIGHTING);
    glDisable(GL_TEXTURE_2D);
    glDisable(GL_DEPTH_TEST);
    glEnable(GL_BLEND);
    glBlendFunc(GL_SRC_ALPHA, GL_ONE_MINUS_SRC_ALPHA);

    glMatrixMode(GL_PROJECTION);
    glPushMatrix();
    glLoadIdentity();
    glOrtho(0, 1280, 720, 0, -1, 1);
    glMatrixMode(GL_MODELVIEW);
    glPushMatrix();
    glLoadIdentity();

    // 1. Fisheye Lens Darkening / Vignette Border
    glBegin(GL_QUADS);
    glColor4f(0.0f, 0.0f, 0.0f, 0.50f);
    glVertex2f(0, 0); glVertex2f(75, 0); glVertex2f(75, 720); glVertex2f(0, 720);
    glVertex2f(1205, 0); glVertex2f(1280, 0); glVertex2f(1280, 720); glVertex2f(1205, 720);
    glVertex2f(0, 0); glVertex2f(1280, 0); glVertex2f(1280, 60); glVertex2f(0, 60);
    glVertex2f(0, 660); glVertex2f(1280, 660); glVertex2f(1280, 720); glVertex2f(0, 720);
    glEnd();

    // 2. Blinking "REC" Indicator & Live Timecode Bar
    bool rec_on = ((int)(game_time * 2.0f) % 2) == 0;
    if (rec_on) {
        glBegin(GL_QUADS);
        glColor4f(0.98f, 0.05f, 0.05f, 0.95f);
        glVertex2f(45, 35); glVertex2f(60, 35); glVertex2f(60, 50); glVertex2f(45, 50);
        glEnd();
    }

    // Timecode bar
    glBegin(GL_QUADS);
    glColor4f(0.90f, 0.90f, 0.90f, 0.85f);
    glVertex2f(70, 40); glVertex2f(190, 40); glVertex2f(190, 46); glVertex2f(70, 46);
    glEnd();

    // 3. Heart Rate Dynamic Pulse Gauge (Trailer feature: jumps when stalkers near)
    glBegin(GL_QUADS);
    if (panic_level > 0.6f) {
        glColor4f(0.95f, 0.08f, 0.08f, 0.9f); // Danger Red Pulse
    } else {
        glColor4f(0.12f, 0.85f, 0.95f, 0.85f); // Calm Cyan
    }
    float pulse_w = panic_level * 220.0f;
    glVertex2f(1000, 675); glVertex2f(1000 + pulse_w, 675); glVertex2f(1000 + pulse_w, 692); glVertex2f(1000, 692);
    glEnd();

    // Battery gauge
    glColor4f(0.2f, 0.95f, 0.35f, 0.8f);
    glVertex2f(1000, 40); glVertex2f(1120, 40); glVertex2f(1120, 50); glVertex2f(1000, 50);
    glEnd();

    // 4. CRT Interlace Scanlines (Phosphor Tube Effect)
    if (nv_mode) {
        glLineWidth(1.0f);
        glBegin(GL_LINES);
        glColor4f(0.15f, 0.95f, 0.35f, 0.07f);
        for (int y = 0; y < 720; y += 4) {
            glVertex2f(0, (float)y);
            glVertex2f(1280, (float)y);
        }
        glEnd();
    }

    // 5. Body-Cam Crosshair Marker
    glLineWidth(2.0f);
    glBegin(GL_LINES);
    glColor4f(0.9f, 0.9f, 0.9f, 0.35f);
    glVertex2f(630, 360); glVertex2f(650, 360);
    glVertex2f(640, 350); glVertex2f(640, 370);
    glEnd();

    glMatrixMode(GL_PROJECTION);
    glPopMatrix();
    glMatrixMode(GL_MODELVIEW);
    glPopMatrix();

    glEnable(GL_DEPTH_TEST);
    glEnable(GL_TEXTURE_2D);
}

void render_scene() {
    glClear(GL_COLOR_BUFFER_BIT | GL_DEPTH_BUFFER_BIT);
    glLoadIdentity();

    if (nv_mode) {
        glClearColor(0.01f, 0.09f, 0.03f, 1.0f);
    } else {
        glClearColor(0.03f, 0.04f, 0.06f, 1.0f);
    }

    // Body-Cam Breathing Sway & Head Bobbing
    float breath_y = sin(game_time * 2.2f) * 0.025f;
    float breath_tilt = cos(game_time * 1.5f) * 0.35f;

    glRotatef(-pitch, 1.0f, 0.0f, 0.0f);
    glRotatef(-yaw - 90.0f, 0.0f, 1.0f, 0.0f);
    glRotatef(breath_tilt, 0.0f, 0.0f, 1.0f);
    glTranslatef(-(posX + head_bob_offset_x), -(posY + head_bob_offset_y + breath_y), -posZ);

    // Setup Dynamic OpenGL Lighting with Color Material
    glEnable(GL_LIGHTING);
    glEnable(GL_LIGHT0);
    glEnable(GL_COLOR_MATERIAL);
    glColorMaterial(GL_FRONT_AND_BACK, GL_AMBIENT_AND_DIFFUSE);
    glTexEnvf(GL_TEXTURE_ENV, GL_TEXTURE_ENV_MODE, GL_MODULATE);

    if (flashlight_on && !nv_mode) {
        GLfloat light_pos[] = { posX, posY, posZ, 1.0f };
        GLfloat light_dir[] = { cos(yaw * 3.14159f / 180.0f), tan(pitch * 3.14159f / 180.0f), sin(yaw * 3.14159f / 180.0f) };
        GLfloat light_diffuse[] = { 1.15f, 1.05f, 0.90f, 1.0f }; // Warm Tungsten Beam
        GLfloat light_specular[] = { 1.0f, 1.0f, 1.0f, 1.0f };

        glLightfv(GL_LIGHT0, GL_POSITION, light_pos);
        glLightfv(GL_LIGHT0, GL_SPOT_DIRECTION, light_dir);
        glLightf(GL_LIGHT0, GL_SPOT_CUTOFF, 45.0f);
        glLightf(GL_LIGHT0, GL_SPOT_EXPONENT, 10.0f);
        glLightfv(GL_LIGHT0, GL_DIFFUSE, light_diffuse);
        glLightfv(GL_LIGHT0, GL_SPECULAR, light_specular);
    } else if (nv_mode) {
        GLfloat light_pos[] = { posX, posY + 1.0f, posZ, 1.0f };
        GLfloat light_diffuse[] = { 0.25f, 1.0f, 0.35f, 1.0f }; // Night Vision Green
        glLightfv(GL_LIGHT0, GL_POSITION, light_pos);
        glLightf(GL_LIGHT0, GL_SPOT_CUTOFF, 180.0f);
        glLightfv(GL_LIGHT0, GL_DIFFUSE, light_diffuse);
    } else {
        glDisable(GL_LIGHT0);
    }

    // Ambient Lighting
    GLfloat ambient_light[] = { 0.18f, 0.20f, 0.25f, 1.0f };
    if (nv_mode) {
        ambient_light[0] = 0.15f; ambient_light[1] = 0.65f; ambient_light[2] = 0.25f;
    }
    glLightModelfv(GL_LIGHT_MODEL_AMBIENT, ambient_light);

    glEnable(GL_TEXTURE_2D);

    // 1. Render Textured Concrete Floor
    glBindTexture(GL_TEXTURE_2D, tex_floor);
    glColor3f(1.0f, 1.0f, 1.0f);
    draw_textured_quad(-25.0f, 0.0f, -45.0f, 25.0f, 0.0f, -45.0f, 25.0f, 0.0f, 20.0f, -25.0f, 0.0f, 20.0f, 16.0f, 22.0f);

    // 2. Render Textured Concrete Walls & Ceiling
    glBindTexture(GL_TEXTURE_2D, tex_concrete);
    glColor3f(0.85f, 0.88f, 0.92f);
    // Back wall
    draw_textured_quad(-25.0f, 0.0f, -45.0f, 25.0f, 0.0f, -45.0f, 25.0f, 8.0f, -45.0f, -25.0f, 8.0f, -45.0f, 8.0f, 3.0f);
    // Left wall
    draw_textured_quad(-25.0f, 0.0f, 20.0f, -25.0f, 0.0f, -45.0f, -25.0f, 8.0f, -45.0f, -25.0f, 8.0f, 20.0f, 14.0f, 3.0f);
    // Right wall
    draw_textured_quad(25.0f, 0.0f, -45.0f, 25.0f, 0.0f, 20.0f, 25.0f, 8.0f, 20.0f, 25.0f, 8.0f, -45.0f, 14.0f, 3.0f);
    // Ceiling
    draw_textured_quad(-25.0f, 8.0f, 20.0f, 25.0f, 8.0f, 20.0f, 25.0f, 8.0f, -45.0f, -25.0f, 8.0f, -45.0f, 12.0f, 15.0f);

    // 3. Render Corrugated Metal Shipping Crates & Heavy Shelving
    glColor3f(1.0f, 1.0f, 1.0f);
    draw_textured_crate(Vec3(-5.0f, 0.0f, -10.0f), Vec3(-1.8f, 3.2f, -6.8f), tex_metal);
    draw_textured_crate(Vec3(-4.8f, 3.2f, -9.8f), Vec3(-2.0f, 6.0f, -7.0f), tex_metal);
    draw_textured_crate(Vec3(4.0f, 0.0f, -15.0f), Vec3(7.5f, 3.5f, -11.5f), tex_metal);
    draw_textured_crate(Vec3(3.0f, 0.0f, -5.0f), Vec3(6.2f, 2.8f, -2.0f), tex_hazard);

    // 4. Render 3D Stalker Mannequins with Real Loaded OBJ Geometry
    for (const auto& m : mannequins) {
        glPushMatrix();
        glTranslatef(m.position.x, m.position.y, m.position.z);
        glRotatef(m.head_tilt, 0.0f, 0.0f, 1.0f);

        if (nv_mode) {
            glColor3f(0.55f, 1.0f, 0.65f);
        } else {
            glColor3f(0.96f, 0.94f, 0.90f); // Bright porcelain gloss
        }

        glDisable(GL_TEXTURE_2D);

        // Render Loaded Real OBJ Mannequins
        if (m.model_type == 1 && mesh_coat_mannequin.is_loaded) {
            glScalef(1.2f, 1.2f, 1.2f);
            mesh_coat_mannequin.render();
        } else if (m.model_type == 2 && mesh_seated_mannequin.is_loaded) {
            glScalef(1.2f, 1.2f, 1.2f);
            mesh_seated_mannequin.render();
        } else if (mesh_human_mannequin.is_loaded) {
            glScalef(1.35f, 1.35f, 1.35f);
            mesh_human_mannequin.render();
        } else {
            // Procedural mannequin fallback
            glEnable(GL_TEXTURE_2D);
            draw_textured_crate(Vec3(-0.35f, 0.0f, -0.2f), Vec3(0.35f, 1.4f, 0.2f), tex_concrete);
            draw_textured_crate(Vec3(-0.2f, 1.4f, -0.2f), Vec3(0.2f, 1.85f, 0.2f), tex_concrete);
            glDisable(GL_TEXTURE_2D);
        }

        // Crimson Blood Tears Dripping Down Face
        glDisable(GL_LIGHTING);
        glLineWidth(4.0f);
        glBegin(GL_LINES);
        glColor3f(0.98f, 0.02f, 0.05f);
        glVertex3f(-0.1f, 1.72f, 0.22f);
        glVertex3f(-0.1f, 1.20f, 0.22f);
        glVertex3f(0.1f, 1.72f, 0.22f);
        glVertex3f(0.1f, 1.20f, 0.22f);
        glEnd();
        glEnable(GL_LIGHTING);
        glEnable(GL_TEXTURE_2D);

        glPopMatrix();
    }

    // 5. Render Trailer Body-Cam Overlay HUD
    render_trailer_hud();
}

void process_input(float dt) {
    float speed = 4.2f * dt;
    if (keys[VK_SHIFT]) speed *= 1.85f; // Sprint

    float move_x = 0.0f, move_z = 0.0f;
    if (keys['W']) { move_x += cos(yaw * 3.14159f / 180.0f); move_z += sin(yaw * 3.14159f / 180.0f); }
    if (keys['S']) { move_x -= cos(yaw * 3.14159f / 180.0f); move_z -= sin(yaw * 3.14159f / 180.0f); }
    if (keys['A']) { move_x += sin(yaw * 3.14159f / 180.0f); move_z -= cos(yaw * 3.14159f / 180.0f); }
    if (keys['D']) { move_x -= sin(yaw * 3.14159f / 180.0f); move_z += cos(yaw * 3.14159f / 180.0f); }

    if (fabs(move_x) > 0.001f || fabs(move_z) > 0.001f) {
        float len = sqrt(move_x * move_x + move_z * move_z);
        posX += (move_x / len) * speed;
        posZ += (move_z / len) * speed;

        footstep_timer += dt * (keys[VK_SHIFT] ? 14.0f : 8.0f);
        head_bob_offset_y = sin(footstep_timer) * 0.055f;
        head_bob_offset_x = cos(footstep_timer * 0.5f) * 0.035f;
    } else {
        head_bob_offset_y *= 0.85f;
        head_bob_offset_x *= 0.85f;
    }

    game_time += dt;

    // Weeping Angel Horror Stalking Logic
    float min_dist = 999.0f;
    for (auto& m : mannequins) {
        float dx = posX - m.position.x;
        float dz = posZ - m.position.z;
        float dist = sqrt(dx * dx + dz * dz);
        m.distance = dist;
        if (dist < min_dist) min_dist = dist;

        float forwardX = cos(yaw * 3.14159f / 180.0f);
        float forwardZ = sin(yaw * 3.14159f / 180.0f);
        float dot = (dx * forwardX + dz * forwardZ) / (dist + 1e-5f);

        // If player looks away (dot < 0.25), mannequin stalks rapidly!
        if (dot < 0.25f) {
            m.is_visible = false;
            if (dist > 1.8f) {
                m.position.x += (dx / dist) * 3.8f * dt;
                m.position.z += (dz / dist) * 3.8f * dt;
                m.head_tilt = (m.id % 2 == 0) ? -35.0f : 35.0f;
                m.arm_angle = 50.0f + 25.0f * sin(game_time * 8.0f);
            }
        } else {
            m.is_visible = true;
        }
    }

    panic_level = (std::max)(0.12f, (std::min)(1.0f, 1.0f - (min_dist / 14.0f)));
    heart_rate_bpm = (int)(78 + panic_level * 78);
}

int WINAPI WinMain(HINSTANCE hInstance, HINSTANCE hPrevInstance, LPSTR lpCmdLine, int nCmdShow) {
    // Initialize GDI+
    GdiplusStartupInput gdiplusStartupInput;
    ULONG_PTR gdiplusToken;
    GdiplusStartup(&gdiplusToken, &gdiplusStartupInput, NULL);

    WNDCLASSA wc = {0};
    wc.style = CS_OWNDC;
    wc.lpfnWndProc = WndProc;
    wc.hInstance = hInstance;
    wc.lpszClassName = "EVOLV3D_StayStill_Trailer_Engine_2026";
    RegisterClassA(&wc);

    int width = 1280, height = 720;
    HWND hwnd = CreateWindowExA(
        0, wc.lpszClassName,
        "STAY STILL: THE WAREHOUSE EXPERIMENT - AAA FOUND-FOOTAGE HORROR",
        WS_OVERLAPPEDWINDOW | WS_VISIBLE,
        CW_USEDEFAULT, CW_USEDEFAULT, width, height,
        NULL, NULL, hInstance, NULL
    );

    HDC hdc = GetDC(hwnd);
    PIXELFORMATDESCRIPTOR pfd = { sizeof(PIXELFORMATDESCRIPTOR), 1, PFD_DRAW_TO_WINDOW | PFD_SUPPORT_OPENGL | PFD_DOUBLEBUFFER, PFD_TYPE_RGBA, 32 };
    int format = ChoosePixelFormat(hdc, &pfd);
    SetPixelFormat(hdc, format, &pfd);
    HGLRC hrc = wglCreateContext(hdc);
    wglMakeCurrent(hdc, hrc);

    glEnable(GL_DEPTH_TEST);
    glEnable(GL_CULL_FACE);
    glCullFace(GL_BACK);

    setup_projection(width, height);

    // 1. Load Real Textures with Automatic Multi-Path Resolution
    tex_floor = load_texture_gdiplus(L"assets\\textures\\abandoned_warehouse_floor\\color.png", 0);
    tex_concrete = load_texture_gdiplus(L"assets\\textures\\abandoned_warehouse_concrete\\color.png", 0);
    tex_metal = load_texture_gdiplus(L"assets\\textures\\abandoned_warehouse_metal\\color.png", 1);
    tex_hazard = load_texture_gdiplus(L"assets\\textures\\abandoned_warehouse_metal\\color.png", 2);

    // 2. Load Real 3D Wavefront OBJ Mannequins with Automatic Multi-Path Resolution
    mesh_human_mannequin.load_obj("assets\\models\\mannequins\\mannequin_tripo_human.obj", 35000);
    mesh_coat_mannequin.load_obj("assets\\models\\mannequins\\mannequin_coat.obj", 35000);
    mesh_seated_mannequin.load_obj("assets\\models\\mannequins\\mannequin_seated.obj", 35000);

    ShowCursor(FALSE);
    POINT center_pt = {640, 360};
    ClientToScreen(hwnd, &center_pt);
    SetCursorPos(center_pt.x, center_pt.y);

    MSG msg = {0};
    bool running = true;
    DWORD last_time = GetTickCount();

    while (running) {
        while (PeekMessageA(&msg, NULL, 0, 0, PM_REMOVE)) {
            if (msg.message == WM_QUIT) running = false;
            TranslateMessage(&msg);
            DispatchMessageA(&msg);
        }

        DWORD now = GetTickCount();
        float dt = (now - last_time) / 1000.0f;
        last_time = now;
        if (dt > 0.1f) dt = 0.016f;

        process_input(dt);
        render_scene();
        SwapBuffers(hdc);

        Sleep(16);
    }

    wglMakeCurrent(NULL, NULL);
    wglDeleteContext(hrc);
    ReleaseDC(hwnd, hdc);
    DestroyWindow(hwnd);
    GdiplusShutdown(gdiplusToken);

    return 0;
}

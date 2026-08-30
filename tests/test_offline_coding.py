"""
Unit & Integration Tests for EVOLV3D Offline Coding Skills & AST Sandboxes.
Verifies AST Code Verification, Python/C++ Sandboxes, and Multi-Language Synthesis.
"""

import pytest
from ryzen_ai.reasoning.ast_verifier import CodeASTVerifier
from ryzen_ai.reasoning.code_sandbox import CodeExecutionSandbox
from ryzen_ai.reasoning.offline_synthesizer import OfflineCodeSynthesizer
from ryzen_ai.reasoning.qwen_coder import Qwen25CoderLocalEngine


def test_ast_verifier_python():
    verifier = CodeASTVerifier()

    # Valid Python code
    valid_py = (
        "def compute_tensors(a: float, b: float) -> float:\n"
        "    \"\"\"Calculates dot product.\"\"\"\n"
        "    return a * b + 1.0\n"
    )
    report = verifier.verify_code(valid_py, "python")
    assert report.is_valid is True
    assert report.syntax_valid is True
    assert report.zero_boilerplate_compliant is True
    assert "compute_tensors" in report.functions_defined

    # Invalid Python code with syntax error
    invalid_py = "def broken(a, b\n    return a +"
    bad_report = verifier.verify_code(invalid_py, "python")
    assert bad_report.is_valid is False
    assert bad_report.syntax_valid is False

    # Code with banned placeholder
    placeholder_py = (
        "def stub():\n"
        "    # TODO: implement later\n"
        "    pass\n"
    )
    ph_report = verifier.verify_code(placeholder_py, "python")
    assert ph_report.is_valid is False
    assert ph_report.zero_boilerplate_compliant is False


def test_ast_verifier_cpp():
    verifier = CodeASTVerifier()

    # Valid C++20 code
    valid_cpp = (
        "#include <iostream>\n"
        "struct Vector3 { float x, y, z; };\n"
        "inline float Dot(const Vector3& a, const Vector3& b) noexcept {\n"
        "    return a.x*b.x + a.y*b.y + a.z*b.z;\n"
        "}\n"
    )
    report = verifier.verify_code(valid_cpp, "cpp")
    assert report.is_valid is True
    assert report.syntax_valid is True
    assert "Vector3" in report.classes_defined

    # Unbalanced braces in C++
    bad_cpp = "struct Test { int a; "
    bad_report = verifier.verify_code(bad_cpp, "cpp")
    assert bad_report.is_valid is False


def test_ast_verifier_shader():
    verifier = CodeASTVerifier()

    valid_shader = (
        "#version 450 core\n"
        "out vec4 FragColor;\n"
        "void main() {\n"
        "    FragColor = vec4(1.0, 0.0, 0.0, 1.0);\n"
        "}\n"
    )
    report = verifier.verify_code(valid_shader, "glsl")
    assert report.is_valid is True

    bad_shader = "out vec4 FragColor; void broken() {}"
    bad_report = verifier.verify_code(bad_shader, "glsl")
    assert bad_report.is_valid is False


def test_code_sandbox_python():
    sandbox = CodeExecutionSandbox()
    good_code = (
        "import math\n"
        "def calculate_hypot(x: float, y: float) -> float:\n"
        "    return math.sqrt(x*x + y*y)\n"
        "val = calculate_hypot(3.0, 4.0)\n"
    )
    res = sandbox.test_python_code(good_code)
    assert res.is_successful is True
    assert "calculate_hypot" in res.diagnostics.get("symbols_defined", [])

    bad_code = "1 / 0"
    bad_res = sandbox.test_python_code(bad_code)
    assert bad_res.is_successful is False
    assert "ZeroDivisionError" in bad_res.error_message


def test_code_sandbox_cpp():
    sandbox = CodeExecutionSandbox()
    cpp_snippet = (
        "#include <iostream>\n"
        "inline int AddNumbers(int a, int b) noexcept { return a + b; }\n"
    )
    res = sandbox.test_cpp_compilation(cpp_snippet)
    assert res.is_successful is True


def test_offline_code_synthesizer():
    synth = OfflineCodeSynthesizer()

    # C++ Synthesis
    cpp_pkg = synth.synthesize_specialized_code("Synthesize Two-Bone IK limb controller in C++", "cpp")
    assert cpp_pkg.target_language == "C++20"
    assert cpp_pkg.is_production_ready is True
    assert "SolveTwoBoneIK" in cpp_pkg.code_content

    # Python Synthesis
    py_pkg = synth.synthesize_specialized_code("Write async zero-copy DMA stream pipeline for AMD NPU", "python")
    assert py_pkg.target_language == "Python"
    assert py_pkg.is_production_ready is True
    assert "XDNA2ZeroCopyDMAStreamer" in py_pkg.code_content

    # Shader Synthesis
    shader_pkg = synth.synthesize_specialized_code("Cook-Torrance PBR surface shader", "glsl")
    assert shader_pkg.target_language == "GLSL"
    assert shader_pkg.is_production_ready is True
    assert "#version 450 core" in shader_pkg.code_content


def test_qwen25_coder_local_engine_end_to_end():
    engine = Qwen25CoderLocalEngine()
    result = engine.generate_code("Create HNSW cosine distance vector index", target_language="python")
    assert result.model_name == "Qwen2.5-Coder-7B-Instruct"
    assert len(result.synthesized_code) > 0
    assert result.ast_audit is not None
    assert result.ast_audit.is_valid is True
    assert result.sandbox_result is not None
    assert result.sandbox_result.is_successful is True

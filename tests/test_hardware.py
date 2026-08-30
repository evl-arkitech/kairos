"""
Unit Tests for AMD Ryzen AI 7 Hardware Manager.
"""

from ryzen_ai.hardware import RyzenHardwareManager, HardwareInfo


def test_hardware_inspection():
    info = RyzenHardwareManager.inspect_ryzen_ai_hardware()
    assert isinstance(info, HardwareInfo)
    assert info.max_npu_tops >= 38.0
    assert len(info.onnx_execution_providers) > 0


def test_npu_telemetry():
    telemetry = RyzenHardwareManager.get_npu_telemetry()
    assert "npu_utilization_percent" in telemetry
    assert "npu_power_watts" in telemetry
    assert telemetry["npu_utilization_percent"] > 0

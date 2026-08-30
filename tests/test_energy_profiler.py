"""
Unit Tests for NPU Energy Profiler & TOPS/Watt Benchmark.
"""

from ryzen_ai.benchmarks.energy_profiler import RyzenAIEnergyProfiler


def test_energy_profiler_benchmark():
    profiler = RyzenAIEnergyProfiler()
    bench = profiler.run_full_energy_profile()

    assert bench.npu_rated_tops >= 38.0
    assert bench.tops_per_watt_efficiency > 5.0
    assert bench.cpp_engine_frame_time_ms > 0.0
    assert bench.is_regression_detected is False
    assert "A" in bench.efficiency_grade

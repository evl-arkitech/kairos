"""
Unit Tests for Multi-Modal Visual Frame-Buffer Inspection & PBR Fidelity Scorer.
"""

import os
from ryzen_ai.games.visual_inspector import VisualFrameBufferInspector


def test_visual_frame_inspector_capture_and_scoring():
    inspector = VisualFrameBufferInspector()

    # 1. Capture simulated PBR frame buffer
    frame_path = inspector.capture_and_synthesize_frame(scene_name="Test Sector")
    assert os.path.exists(frame_path)
    assert os.path.getsize(frame_path) > 0

    # 2. Inspect frame
    report = inspector.inspect_frame(frame_path, scene_name="Test Sector")
    assert report.overall_fidelity_score >= 80.0
    assert report.is_aaa_certified is True
    assert report.aces_hdr_exposure_score > 90.0

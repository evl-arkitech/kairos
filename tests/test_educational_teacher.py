"""
Unit Tests for EcosystemEducationalTeacher & Lesson Document Generation.
"""

import os
from ryzen_ai.cron.educational_teacher import EcosystemEducationalTeacher, EducationalLesson


def test_educational_teacher_generation():
    teacher = EcosystemEducationalTeacher()
    dummy_cron_summary = {
        "warehouse_experiments": {"status": "SUCCESS"},
        "mimik_zero_trust": {"status": "SUCCESS"},
        "self_evaluation_upgrade": {"status": "SUCCESS"}
    }

    lesson = teacher.generate_lesson_document(dummy_cron_summary)

    assert isinstance(lesson, EducationalLesson)
    assert "EVOLV3D Masterclass" in lesson.title
    assert len(lesson.core_concepts) >= 4
    assert len(lesson.key_terms) >= 4
    assert os.path.exists(lesson.filepath)

    with open(lesson.filepath, "r", encoding="utf-8") as f:
        content = f.read()
        assert "# 🎓 EVOLV3D CODING MASTERCLASS & LESSON MANUAL" in content
        assert "ZeroCopySRAMTiler" in content
        assert "Hands-on Exercise" in content

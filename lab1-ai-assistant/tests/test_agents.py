"""Unit and fixture-based tests for AI Assistant agents and domain models."""

import csv
from pathlib import Path

import pytest

from ai_assistant.agents.campus_core import check_shuttle, process_readings, recommend_study_space
from ai_assistant.agents.timetable import demo_rule_change
from ai_assistant.agents.timetable_core import format_time, generate_timetable
from ai_assistant.agents.tutor_core import classify_level, get_content
from ai_assistant.core.models import (
    BuildingZone,
    ProficiencyLevel,
    SensorReading,
    StudentMetrics,
    Subject,
)
from ai_assistant.core.validation import (
    parse_finite_float,
    validate_float_range,
    validate_int_range,
    validate_non_empty,
)

FIXTURES_DIR = Path(__file__).parent / "fixtures"


def _load_csv_rows(filename: str) -> list[list[str]]:
    path = FIXTURES_DIR / filename
    rows: list[list[str]] = []
    with path.open(newline="", encoding="utf-8") as handle:
        for line in handle:
            stripped = line.strip()
            if not stripped or stripped.startswith("#"):
                continue
            rows.extend(csv.reader([stripped]))
    return rows


def test_subject_validation():
    with pytest.raises(ValueError):
        Subject("   ", 3, 5)
    with pytest.raises(ValueError):
        Subject("ML", 0, 5)
    with pytest.raises(ValueError):
        Subject("ML", 6, 5)
    with pytest.raises(ValueError):
        Subject("ML", 3, 0)


def test_sensor_reading_validation():
    with pytest.raises(ValueError):
        SensorReading(BuildingZone.SJT_BLOCK, -1, True, True, 20, False)
    with pytest.raises(ValueError):
        SensorReading(BuildingZone.SJT_BLOCK, 101, True, True, 20, False)
    with pytest.raises(ValueError):
        SensorReading(BuildingZone.SJT_BLOCK, 50, True, True, -5, False)


def test_student_metrics_validation():
    with pytest.raises(ValueError):
        StudentMetrics(float("nan"), 30.0)
    with pytest.raises(ValueError):
        StudentMetrics(105.0, 30.0)
    with pytest.raises(ValueError):
        StudentMetrics(50.0, 0.0)
    with pytest.raises(ValueError):
        StudentMetrics(50.0, float("inf"))


def test_validation_helpers():
    assert parse_finite_float(" 12.5 ") == pytest.approx(12.5)
    assert parse_finite_float("nan") is None
    assert parse_finite_float("inf") is None
    assert parse_finite_float("abc") is None

    float_validator = validate_float_range(0.0, 100.0)
    assert float_validator("0") is True
    assert float_validator("100") is True
    assert float_validator("-0.1") is False
    assert float_validator("100.1") is False
    assert float_validator("inf") is False

    strict_validator = validate_float_range(0.0, inclusive_min=False)
    assert strict_validator("0") is False
    assert strict_validator("0.01") is True

    int_validator = validate_int_range(1, 5)
    assert int_validator("1") is True
    assert int_validator("5") is True
    assert int_validator("0") is False
    assert int_validator("6") is False
    assert int_validator("2.5") is False

    assert validate_non_empty("AI") is True
    assert validate_non_empty("   ") is False


def test_timetable_basic():
    subjects = [Subject("ML", 5, 2), Subject("AI", 4, 5), Subject("DM", 3, 10)]
    tt = generate_timetable(subjects, 6.0)
    assert len(tt.schedule) > 0
    assert tt.total_hours == pytest.approx(6.0)
    study_hours = sum(s.end_hour - s.start_hour for s in tt.schedule if not s.is_break)
    assert study_hours == pytest.approx(6.0)


def test_timetable_zero_hours_and_empty_subjects():
    tt_zero = generate_timetable([Subject("ML", 5, 2)], 0.0)
    assert tt_zero.total_hours == 0.0
    assert tt_zero.schedule == []

    tt_empty = generate_timetable([], 6.0)
    assert tt_empty.total_hours == 0.0
    assert tt_empty.schedule == []


def test_timetable_breaks_and_cap_without_global_mutation():
    subjects = [Subject("ML", 5, 1)]
    tt = generate_timetable(
        subjects,
        4.0,
        max_subject_hours=5.0,
        break_trigger_hours=1.5,
        break_duration_hours=0.25,
    )
    breaks = [s for s in tt.schedule if s.is_break]
    assert len(breaks) >= 1
    assert breaks[0].end_hour - breaks[0].start_hour == pytest.approx(0.25)

    tt_capped = generate_timetable(subjects, 6.0, max_subject_hours=2.0)
    ml_hours = sum(s.end_hour - s.start_hour for s in tt_capped.schedule if s.subject == "ML")
    assert ml_hours == pytest.approx(2.0)
    assert tt_capped.total_hours == pytest.approx(2.0)


def test_timetable_duplicate_subjects_rejected():
    with pytest.raises(ValueError, match="Duplicate"):
        generate_timetable([Subject("ML", 5, 2), Subject("ml", 3, 4)], 4.0)


def test_format_time_precision():
    assert format_time(9.0) == "09:00"
    assert format_time(9.25) == "09:15"
    assert format_time(9.999999) == "10:00"
    assert format_time(24.5) == "00:30"


def test_timetable_from_fixture():
    subjects = [Subject(name, int(diff), int(days)) for name, diff, days in _load_csv_rows("subjects.csv")]
    tt = generate_timetable(subjects, 8.0)
    assert tt.total_hours == pytest.approx(8.0)
    assert len(tt.subjects_covered) == len(subjects)


def test_campus_empty_shutdown():
    readings = [SensorReading(BuildingZone.SJT_BLOCK, 0, True, True, 10, False)]
    actions = process_readings(readings)
    act_types = {a["action"] for a in actions}
    assert "TURN_OFF_AC" in act_types
    assert "TURN_OFF_LIGHTS" in act_types


def test_campus_overcrowd_and_quiet_space():
    readings = [
        SensorReading(BuildingZone.PERIYAR_LIBRARY, 30, True, True, 35, True),
        SensorReading(BuildingZone.TT_BLOCK, 45, True, True, 50, True),
        SensorReading(BuildingZone.PRP_BLOCK, 90, True, True, 60, True),
    ]
    actions = process_readings(readings)
    assert any(a["action"] == "FLAG_OVERCROWDED" and a["zone"] == "PRP Block" for a in actions)
    assert recommend_study_space(readings) == BuildingZone.PERIYAR_LIBRARY


def test_campus_no_quiet_and_shuttle():
    readings = [
        SensorReading(BuildingZone.PERIYAR_LIBRARY, 85, True, True, 60, True),
        SensorReading(BuildingZone.SJT_BLOCK, 20, True, True, 50, False),
    ]
    assert recommend_study_space(readings) is None
    assert check_shuttle(readings, BuildingZone.PERIYAR_LIBRARY) == "Available"
    assert check_shuttle(readings, BuildingZone.SJT_BLOCK) == "Not Available"
    assert check_shuttle(readings, BuildingZone.TT_BLOCK) == "Unknown zone"


def test_campus_from_fixture():
    zone_by_value = {z.value: z for z in BuildingZone}
    readings = [
        SensorReading(
            zone=zone_by_value[zone],
            occupancy_percent=int(occ),
            ac_on=ac.lower() == "true",
            lights_on=lights.lower() == "true",
            noise_level=int(noise),
            shuttle_available=shuttle.lower() == "true",
        )
        for zone, occ, ac, lights, noise, shuttle in _load_csv_rows("campus_readings.csv")
    ]
    actions = process_readings(readings)
    assert len(actions) >= 4
    assert recommend_study_space(readings) == BuildingZone.SJT_BLOCK


def test_tutor_classification_and_content():
    assert classify_level(StudentMetrics(25, 110)) == ProficiencyLevel.BASIC
    assert classify_level(StudentMetrics(55, 65)) == ProficiencyLevel.INTERMEDIATE
    assert classify_level(StudentMetrics(88, 28)) == ProficiencyLevel.ADVANCED

    for lvl in ProficiencyLevel:
        content = get_content("Test", lvl)
        assert content.level == lvl
        assert "Test" in content.explanation
        assert len(content.example) > 0
        assert len(content.exercise) > 0

    with pytest.raises(ValueError):
        get_content("   ", ProficiencyLevel.BASIC)


def test_tutor_from_fixture():
    for label, score, rt in _load_csv_rows("student_metrics.csv"):
        level = classify_level(StudentMetrics(float(score), float(rt)))
        assert isinstance(level, ProficiencyLevel), f"Unexpected level for {label}"


def test_rule_change_demo_runs():
    demo_rule_change()

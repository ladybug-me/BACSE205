#!/usr/bin/env python3
"""
Automated Test Suite for VIT AI Assistant (Modular)
BACSE205 Assessment 1
REG_NO: 25BCE2461
"""

from ai_assistant.core.models import Subject, SensorReading, BuildingZone, StudentMetrics, ProficiencyLevel
from ai_assistant.agents.timetable_core import generate_timetable
from ai_assistant.agents.campus_core import process_readings, recommend_study_space, check_shuttle
from ai_assistant.agents.tutor_core import classify_level, get_content

REG_NO = "25BCE2461"

def print_test_header(name: str):
    print(f"\n{'='*70}")
    print(f"REG_NO: {REG_NO}")
    print(f"TEST: {name}")
    print(f"{'='*70}")

def assert_equal(actual, expected, msg=""):
    if actual != expected:
        raise AssertionError(f"{msg}: expected {expected}, got {actual}")

def test_timetable_basic():
    print_test_header("TimetableAgent - Basic Allocation")
    subjects = [Subject("ML", 5, 2), Subject("AI", 4, 5), Subject("DM", 3, 10)]
    tt = generate_timetable(subjects, 6.0)
    assert_equal(len(tt.schedule) > 0, True)
    assert_equal(tt.total_hours, 6.0)
    total = sum(s.end_hour - s.start_hour for s in tt.schedule if not s.is_break)
    assert_equal(round(total, 1), 6.0)
    print("  PASSED")

def test_timetable_zero_hours():
    print_test_header("TimetableAgent - Zero Hours")
    tt = generate_timetable([Subject("ML", 5, 2)], 0.0)
    assert_equal(tt.total_hours, 0.0)
    assert_equal(len(tt.schedule), 0)
    print("  PASSED")

def test_timetable_empty_subjects():
    print_test_header("TimetableAgent - Empty Subjects")
    tt = generate_timetable([], 6.0)
    assert_equal(len(tt.schedule), 0)
    print("  PASSED")

def test_timetable_breaks():
    print_test_header("TimetableAgent - Break Insertion")
    from ai_assistant.agents.timetable_core import BREAK_TRIGGER_HOURS, BREAK_DURATION_HOURS
    subjects = [Subject("ML", 5, 1)]
    # Temporarily adjust for test
    import ai_assistant.agents.timetable_core as tc
    old_trigger = tc.BREAK_TRIGGER_HOURS
    old_dur = tc.BREAK_DURATION_HOURS
    old_max = tc.MAX_SUBJECT_HOURS
    tc.BREAK_TRIGGER_HOURS = 1.5
    tc.BREAK_DURATION_HOURS = 0.25
    tc.MAX_SUBJECT_HOURS = 5.0
    try:
        tt = generate_timetable(subjects, 4.0)
        breaks = [s for s in tt.schedule if s.is_break]
        assert_equal(len(breaks) >= 1, True)
        assert_equal(breaks[0].end_hour - breaks[0].start_hour, 0.25)
        print("  PASSED")
    finally:
        tc.BREAK_TRIGGER_HOURS = old_trigger
        tc.BREAK_DURATION_HOURS = old_dur
        tc.MAX_SUBJECT_HOURS = old_max

def test_timetable_max_cap():
    print_test_header("TimetableAgent - Max Subject Cap")
    subjects = [Subject("ML", 5, 1)]
    import ai_assistant.agents.timetable_core as tc
    old_max = tc.MAX_SUBJECT_HOURS
    tc.MAX_SUBJECT_HOURS = 2.0
    try:
        tt = generate_timetable(subjects, 6.0)
        ml_hours = sum(s.end_hour - s.start_hour for s in tt.schedule if s.subject == "ML")
        assert_equal(ml_hours <= 2.0 + 0.01, True)
        print("  PASSED")
    finally:
        tc.MAX_SUBJECT_HOURS = old_max

def test_campus_empty_shutdown():
    print_test_header("CampusAgent - Empty Room Shutdown")
    readings = [SensorReading(BuildingZone.SJT_BLOCK, 0, True, True, 10, False)]
    actions = process_readings(readings)
    act_types = {a["action"] for a in actions}
    assert_equal("TURN_OFF_AC" in act_types, True)
    assert_equal("TURN_OFF_LIGHTS" in act_types, True)
    print("  PASSED")

def test_campus_overcrowd():
    print_test_header("CampusAgent - Overcrowd Flag")
    readings = [SensorReading(BuildingZone.PRP_BLOCK, 90, True, True, 60, True)]
    actions = process_readings(readings)
    act_types = {a["action"] for a in actions}
    assert_equal("FLAG_OVERCROWDED" in act_types, True)
    print("  PASSED")

def test_campus_quiet_space():
    print_test_header("CampusAgent - Quiet Space Recommendation")
    readings = [
        SensorReading(BuildingZone.PERIYAR_LIBRARY, 30, True, True, 35, True),
        SensorReading(BuildingZone.TT_BLOCK, 45, True, True, 50, True),
    ]
    rec = recommend_study_space(readings)
    assert_equal(rec, BuildingZone.PERIYAR_LIBRARY)
    print("  PASSED")

def test_campus_no_quiet():
    print_test_header("CampusAgent - No Quiet Space")
    readings = [
        SensorReading(BuildingZone.PERIYAR_LIBRARY, 85, True, True, 60, True),
        SensorReading(BuildingZone.TT_BLOCK, 90, True, True, 70, True),
    ]
    rec = recommend_study_space(readings)
    assert_equal(rec, None)
    print("  PASSED")

def test_campus_shuttle():
    print_test_header("CampusAgent - Shuttle Check")
    readings = [
        SensorReading(BuildingZone.PERIYAR_LIBRARY, 50, True, True, 40, True),
        SensorReading(BuildingZone.SJT_BLOCK, 20, True, True, 30, False),
    ]
    assert_equal(check_shuttle(readings, BuildingZone.PERIYAR_LIBRARY), "Available")
    assert_equal(check_shuttle(readings, BuildingZone.SJT_BLOCK), "Not Available")
    assert_equal(check_shuttle(readings, BuildingZone.TT_BLOCK), "Unknown zone")
    print("  PASSED")

def test_tutor_basic():
    print_test_header("TutorAgent - Basic Classification")
    level = classify_level(StudentMetrics(25, 110))
    assert_equal(level, ProficiencyLevel.BASIC)
    print("  PASSED")

def test_tutor_intermediate():
    print_test_header("TutorAgent - Intermediate Classification")
    level = classify_level(StudentMetrics(55, 65))
    assert_equal(level, ProficiencyLevel.INTERMEDIATE)
    print("  PASSED")

def test_tutor_advanced():
    print_test_header("TutorAgent - Advanced Classification")
    level = classify_level(StudentMetrics(88, 28))
    assert_equal(level, ProficiencyLevel.ADVANCED)
    print("  PASSED")

def test_tutor_content():
    print_test_header("TutorAgent - Content Generation")
    for lvl in ProficiencyLevel:
        c = get_content("Test", lvl)
        assert_equal(c.level, lvl)
        assert_equal("Test" in c.explanation, True)
        assert_equal(len(c.example) > 0, True)
        assert_equal(len(c.exercise) > 0, True)
    print("  PASSED")

def test_rule_change():
    print_test_header("Rule Change Demo - Execution")
    from ai_assistant.agents.timetable_core import demo_rule_change
    demo_rule_change()
    print("  PASSED")

def run_all():
    print(f"\n{'#'*70}")
    print(f"REG_NO: {REG_NO}")
    print(f"VIT AI ASSISTANT - MODULAR TEST SUITE")
    print(f"BACSE205 Assessment 1")
    print(f"{'#'*70}")

    tests = [
        test_timetable_basic,
        test_timetable_zero_hours,
        test_timetable_empty_subjects,
        test_timetable_breaks,
        test_timetable_max_cap,
        test_campus_empty_shutdown,
        test_campus_overcrowd,
        test_campus_quiet_space,
        test_campus_no_quiet,
        test_campus_shuttle,
        test_tutor_basic,
        test_tutor_intermediate,
        test_tutor_advanced,
        test_tutor_content,
        test_rule_change,
    ]

def run_all():
    print(f"\n{'#'*70}")
    print(f"REG_NO: {REG_NO}")
    print(f"VIT AI ASSISTANT - MODULAR TEST SUITE")
    print(f"BACSE205 Assessment 1")
    print(f"{'#'*70}")

    tests = [
        test_timetable_basic,
        test_timetable_zero_hours,
        test_timetable_empty_subjects,
        test_timetable_breaks,
        test_timetable_max_cap,
        test_campus_empty_shutdown,
        test_campus_overcrowd,
        test_campus_quiet_space,
        test_campus_no_quiet,
        test_campus_shuttle,
        test_tutor_basic,
        test_tutor_intermediate,
        test_tutor_advanced,
        test_tutor_content,
        test_rule_change,
    ]

    passed = failed = 0
    for t in tests:
        try:
            t()
            passed += 1
        except Exception as e:
            failed += 1
            print(f"  FAILED: {e}")

    print(f"\n{'='*70}")
    print(f"REG_NO: {REG_NO}")
    print(f"TEST SUMMARY: {passed} passed, {failed} failed")
    print(f"{'='*70}")
    if failed:
        sys.exit(1)

if __name__ == "__main__":
    run_all()
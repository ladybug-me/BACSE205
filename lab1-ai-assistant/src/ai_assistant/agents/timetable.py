"""Interactive CLI interface for the Study Timetable Recommender agent."""

import questionary

from ..core.models import Subject
from ..core.validation import validate_float_range, validate_int_range
from ..ui.styles import (
    console,
    print_error,
    print_header,
    print_kv,
    print_section,
    print_subsection,
    print_success,
    print_table,
)
from .timetable_core import (
    BREAK_DURATION_HOURS,
    BREAK_TRIGGER_HOURS,
    MAX_SUBJECT_HOURS,
    Timetable,
    format_time,
    generate_timetable,
)


def print_timetable(tt: Timetable) -> None:
    """Render a Timetable and its per-subject allocation breakdown."""
    print_subsection(f"Total slots: {len(tt.schedule)}, Study Hours: {tt.total_hours:.2f}")
    rows = []
    for slot in tt.schedule:
        tag = f"BREAK ({round(BREAK_DURATION_HOURS * 60)} min)" if slot.is_break else slot.subject
        duration = slot.end_hour - slot.start_hour
        rows.append([
            f"{format_time(slot.start_hour)}–{format_time(slot.end_hour)}",
            f"{duration:.2f}h",
            tag,
        ])
    print_table("Schedule", ["Time", "Duration", "Activity"], rows)

    print_subsection("Allocation Breakdown")
    alloc_rows = []
    total_alloc = 0.0
    for subj in tt.subjects_covered:
        alloc = sum(slot.end_hour - slot.start_hour for slot in tt.schedule if slot.subject == subj)
        total_alloc += alloc
        alloc_rows.append([subj, f"{alloc:.2f}h"])
    alloc_rows.append(["Total", f"{total_alloc:.2f}h"])
    print_table("Allocations", ["Subject", "Hours"], alloc_rows)


def _summarize_allocations(tt: Timetable) -> str:
    parts = []
    for subj in tt.subjects_covered:
        alloc = sum(slot.end_hour - slot.start_hour for slot in tt.schedule if slot.subject == subj)
        parts.append(f"{subj}={alloc:.1f}h")
    return ", ".join(parts)


def demo_rule_change() -> None:
    """Demonstrate the effect of changing the daily per-subject hour cap."""
    subjects = [
        Subject("ML", 5, 2),
        Subject("AI", 4, 5),
        Subject("DM", 3, 10),
    ]

    print_header("RULE CHANGE: MAX_SUBJECT_HOURS_DAILY 3.0 → 2.0")

    print_section("BEFORE (cap=3.0)")
    tt_before = generate_timetable(subjects, 8.0, max_subject_hours=3.0)
    print_timetable(tt_before)

    print_section("AFTER (cap=2.0)")
    tt_after = generate_timetable(subjects, 8.0, max_subject_hours=2.0)
    print_timetable(tt_after)

    print_section("IMPACT")
    print_kv("Before", f"{_summarize_allocations(tt_before)} (ML dominates)")
    print_kv("After", f"{_summarize_allocations(tt_after)} (balanced)")
    print_kv("Result", "Prevents single-subject burnout, better retention")


async def run_timetable_agent() -> None:
    """Run the interactive Study Timetable Recommender agent."""
    print_header("STUDY TIMETABLE RECOMMENDER AGENT")
    print_section("Rule-Based: Urgency scoring + proportional allocation + scheduling rules")
    print_subsection("Formula: urgency = difficulty / days_until_exam")
    print_subsection(
        f"Rules: break every ≥{BREAK_TRIGGER_HOURS}h, max {MAX_SUBJECT_HOURS}h/subject/day"
    )

    subjects = await collect_subjects()
    if not subjects:
        return

    daily_hours = await questionary.text(
        "Daily study hours (0.5-24):",
        default="6",
        validate=validate_float_range(0.5, 24.0),
    ).ask_async()
    if daily_hours is None:
        return

    start_time = await questionary.text(
        "Preferred start hour (0-23.5, e.g., 9 for 9 AM):",
        default="9",
        validate=validate_float_range(0.0, 23.5),
    ).ask_async()
    if start_time is None:
        return

    print_section("Generating Timetable...")
    timetable = generate_timetable(subjects, float(daily_hours), float(start_time))
    print_timetable(timetable)
    print_success("Timetable generated")


async def collect_subjects() -> list[Subject]:
    """Prompt the user to enter subjects and their exam urgency metadata."""
    subjects: list[Subject] = []
    seen: set[str] = set()

    while True:
        console.print()
        name = await questionary.text(
            "Subject name (empty to finish):",
        ).ask_async()
        if name is None:
            return []
        name = name.strip()
        if not name:
            break
        if name.lower() in seen:
            print_error(f"Subject '{name}' already added. Please enter a different subject.")
            continue

        difficulty = await questionary.text(
            f"Difficulty 1-5 for {name}:",
            default="3",
            validate=validate_int_range(1, 5),
        ).ask_async()
        if difficulty is None:
            return []

        days = await questionary.text(
            f"Days until exam for {name}:",
            default="7",
            validate=validate_int_range(1, 3650),
        ).ask_async()
        if days is None:
            return []

        subjects.append(Subject(name=name, difficulty=int(difficulty), days_until_exam=int(days)))
        seen.add(name.lower())
        print_success(f"Added: {name} (difficulty={difficulty}, days={days})")

    if not subjects:
        print_error("No subjects added")
        return []

    print_section("Subjects Summary")
    rows = [[s.name, str(s.difficulty), str(s.days_until_exam), f"{s.urgency:.2f}"] for s in subjects]
    print_table("Subjects", ["Subject", "Difficulty", "Days Left", "Urgency"], rows)
    return subjects

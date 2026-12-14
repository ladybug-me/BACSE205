import questionary

from ..ui.styles import console, print_header, print_section, print_subsection, print_kv, print_success, print_error, print_table
from ..core.models import Subject

async def run_timetable_agent():
    print_header("STUDY TIMETABLE RECOMMENDER AGENT")
    print_section("Rule-Based: Urgency scoring + proportional allocation + scheduling rules")
    print_subsection("Formula: urgency = difficulty / days_until_exam")
    print_subsection("Rules: break every ≥1.5h, max 3h/subject/day")

    subjects = await collect_subjects()
    if not subjects:
        return

    daily_hours = await questionary.text(
        "Daily study hours:",
        default="6",
        validate=lambda x: x.replace(".", "", 1).isdigit() and float(x) > 0,
    ).ask_async()
    if daily_hours is None:
        return
    daily_hours = float(daily_hours)

    start_time = await questionary.text(
        "Preferred start hour (e.g., 9 for 9 AM):",
        default="9",
        validate=lambda x: x.replace(".", "", 1).isdigit(),
    ).ask_async()
    if start_time is None:
        return
    start_time = float(start_time)

    print_section("Generating Timetable...")
    from .timetable_core import generate_timetable, print_timetable
    timetable = generate_timetable(subjects, daily_hours, start_time)
    print_timetable(timetable)
    print_success("Timetable generated")

async def collect_subjects() -> list[Subject]:
    subjects = []
    while True:
        console.print()
        name = await questionary.text(
            "Subject name (empty to finish):",
            validate=lambda x: len(x) > 0 or len(x) == 0,
        ).ask_async()
        if not name:
            break

        difficulty = await questionary.text(
            f"Difficulty 1-5 for {name}:",
            default="3",
            validate=lambda x: x.isdigit() and 1 <= int(x) <= 5,
        ).ask_async()
        if difficulty is None:
            return []

        days = await questionary.text(
            f"Days until exam for {name}:",
            default="7",
            validate=lambda x: x.isdigit() and int(x) > 0,
        ).ask_async()
        if days is None:
            return []

        subjects.append(Subject(name=name, difficulty=int(difficulty), days_until_exam=int(days)))
        print_success(f"Added: {name} (difficulty={difficulty}, days={days})")

    if not subjects:
        print_error("No subjects added")
        return []

    # Show summary
    print_section("Subjects Summary")
    rows = []
    for s in subjects:
        rows.append([s.name, str(s.difficulty), str(s.days_until_exam), f"{s.urgency:.2f}"])
    print_table("Subjects", ["Subject", "Difficulty", "Days Left", "Urgency"], rows)
    return subjects
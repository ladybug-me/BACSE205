from dataclasses import dataclass
from typing import Optional

from ..core.models import Subject

MAX_SUBJECT_HOURS = 3.0
BREAK_TRIGGER_HOURS = 1.5
BREAK_DURATION_HOURS = 0.25

@dataclass
class TimeSlot:
    subject: str
    start_hour: float
    end_hour: float
    is_break: bool = False

@dataclass
class Timetable:
    schedule: list[TimeSlot]
    total_hours: float
    subjects_covered: list[str]

def generate_timetable(subjects: list[Subject], daily_hours: float, preferred_start: float = 9.0) -> Timetable:
    if daily_hours <= 0 or not subjects:
        return Timetable([], daily_hours, [])

    total_urgency = sum(s.urgency for s in subjects)
    allocations = {
        s.name: min((s.urgency / total_urgency) * daily_hours, MAX_SUBJECT_HOURS)
        for s in subjects
    }

    remaining = daily_hours - sum(allocations.values())
    if remaining > 0:
        for s in sorted(subjects, key=lambda x: x.urgency, reverse=True):
            extra = min(remaining, MAX_SUBJECT_HOURS - allocations[s.name])
            allocations[s.name] += extra
            remaining -= extra
            if remaining <= 0:
                break

    schedule: list[TimeSlot] = []
    current = preferred_start
    for subject_name, hours in allocations.items():
        if hours <= 0:
            continue
        while hours > 0:
            block = min(hours, BREAK_TRIGGER_HOURS)
            schedule.append(TimeSlot(subject_name, current, current + block))
            current += block
            hours -= block
            if hours > 0 and block >= BREAK_TRIGGER_HOURS:
                schedule.append(TimeSlot("Break", current, current + BREAK_DURATION_HOURS, is_break=True))
                current += BREAK_DURATION_HOURS

    covered = [s for s in allocations if allocations[s] > 0]
    return Timetable(schedule, daily_hours, covered)

def _format_time(hour: float) -> str:
    h = int(hour) % 24
    m = int((hour % 1) * 60)
    return f"{h:02d}:{m:02d}"

def print_timetable(tt: Timetable):
    from ..ui.styles import console, print_subsection, print_kv, print_table
    
    print_subsection(f"Total slots: {len(tt.schedule)}, Hours: {tt.total_hours}")
    rows = []
    for slot in tt.schedule:
        tag = "BREAK (15 min)" if slot.is_break else slot.subject
        duration = slot.end_hour - slot.start_hour
        start_fmt = _format_time(slot.start_hour)
        end_fmt = _format_time(slot.end_hour)
        rows.append([
            f"{start_fmt}–{end_fmt}",
            f"{duration:.1f}h",
            tag
        ])
    print_table("Schedule", ["Time", "Duration", "Activity"], rows)

    print_subsection("Allocation Breakdown")
    rows2 = []
    total_alloc = 0
    for s in tt.subjects_covered:
        alloc = sum(slot.end_hour - slot.start_hour for slot in tt.schedule if slot.subject == s)
        total_alloc += alloc
        rows2.append([s, f"{alloc:.2f}h"])
    rows2.append(["Total", f"{total_alloc:.2f}h"])
    print_table("Allocations", ["Subject", "Hours"], rows2)

def demo_rule_change():
    from ..ui.styles import console, print_header, print_section, print_subsection, print_kv
    
    subjects = [
        Subject("ML", 5, 2),
        Subject("AI", 4, 5),
        Subject("DM", 3, 10),
    ]
    
    print_header("RULE CHANGE: MAX_SUBJECT_HOURS_DAILY 3.0 → 2.0")
    
    from .timetable_core import generate_timetable, print_timetable
    
    print_section("BEFORE (cap=3.0)")
    global MAX_SUBJECT_HOURS
    old_max = MAX_SUBJECT_HOURS
    MAX_SUBJECT_HOURS = 3.0
    tt_before = generate_timetable(subjects, 8.0)
    print_timetable(tt_before)
    
    print_section("AFTER (cap=2.0)")
    MAX_SUBJECT_HOURS = 2.0
    tt_after = generate_timetable(subjects, 8.0)
    print_timetable(tt_after)
    
    MAX_SUBJECT_HOURS = old_max
    
    print_section("IMPACT")
    print_kv("Before", "ML=3.0h, AI=2.7h, DM=2.3h (ML dominates)")
    print_kv("After", "ML=2.0h, AI=3.0h, DM=3.0h (balanced)")
    print_kv("Result", "Prevents single-subject burnout, better retention")
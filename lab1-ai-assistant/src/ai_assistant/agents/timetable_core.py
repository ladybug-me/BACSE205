"""Pure domain logic for the rule-based Study Timetable Recommender agent."""

from dataclasses import dataclass

from ..core.models import Subject

MAX_SUBJECT_HOURS = 3.0
BREAK_TRIGGER_HOURS = 1.5
BREAK_DURATION_HOURS = 0.25
_EPS = 1e-9


@dataclass
class TimeSlot:
    """Represents a single scheduled study or break block."""

    subject: str
    start_hour: float
    end_hour: float
    is_break: bool = False


@dataclass
class Timetable:
    """Represents a generated daily study schedule."""

    schedule: list[TimeSlot]
    total_hours: float
    subjects_covered: list[str]


def format_time(hour: float) -> str:
    """Format a fractional hour (e.g. 9.25) as HH:MM."""
    total_minutes = round(hour * 60) % (24 * 60)
    h, m = divmod(total_minutes, 60)
    return f"{h:02d}:{m:02d}"


def generate_timetable(
    subjects: list[Subject],
    daily_hours: float,
    preferred_start: float = 9.0,
    *,
    max_subject_hours: float = MAX_SUBJECT_HOURS,
    break_trigger_hours: float = BREAK_TRIGGER_HOURS,
    break_duration_hours: float = BREAK_DURATION_HOURS,
) -> Timetable:
    """Generate a rule-based study timetable weighted by subject urgency."""
    if max_subject_hours <= 0:
        raise ValueError(f"max_subject_hours must be > 0, got {max_subject_hours}.")
    if break_trigger_hours <= 0:
        raise ValueError(f"break_trigger_hours must be > 0, got {break_trigger_hours}.")
    if break_duration_hours < 0:
        raise ValueError(f"break_duration_hours must be >= 0, got {break_duration_hours}.")

    if daily_hours <= 0 or not subjects:
        return Timetable([], 0.0, [])

    seen_names: set[str] = set()
    for s in subjects:
        key = s.name.lower()
        if key in seen_names:
            raise ValueError(f"Duplicate subject name: {s.name!r}")
        seen_names.add(key)

    total_urgency = sum(s.urgency for s in subjects)
    if total_urgency <= 0:
        return Timetable([], 0.0, [])

    allocations = {
        s.name: min((s.urgency / total_urgency) * daily_hours, max_subject_hours)
        for s in subjects
    }

    remaining = daily_hours - sum(allocations.values())
    if remaining > _EPS:
        for s in sorted(subjects, key=lambda x: x.urgency, reverse=True):
            extra = min(remaining, max_subject_hours - allocations[s.name])
            if extra > _EPS:
                allocations[s.name] += extra
                remaining -= extra
            if remaining <= _EPS:
                break

    schedule: list[TimeSlot] = []
    current = preferred_start
    for subject_name, hours in allocations.items():
        if hours <= _EPS:
            continue
        while hours > _EPS:
            block = min(hours, break_trigger_hours)
            schedule.append(TimeSlot(subject_name, current, current + block))
            current += block
            hours -= block
            if hours > _EPS and block >= break_trigger_hours - _EPS and break_duration_hours > 0:
                schedule.append(TimeSlot("Break", current, current + break_duration_hours, is_break=True))
                current += break_duration_hours

    covered = [s for s in allocations if allocations[s] > _EPS]
    allocated_total = round(
        sum(slot.end_hour - slot.start_hour for slot in schedule if not slot.is_break),
        6,
    )
    return Timetable(schedule, allocated_total, covered)

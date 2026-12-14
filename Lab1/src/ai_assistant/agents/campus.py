"""Interactive CLI interface for the Smart Campus Management agent."""

import questionary

from ..core.models import BuildingZone, SensorReading
from ..core.validation import validate_int_range
from ..ui.styles import (
    console,
    print_error,
    print_header,
    print_kv,
    print_section,
    print_subsection,
    print_success,
)
from .campus_core import (
    OVERCROWD_THRESHOLD,
    QUIET_NOISE_THRESHOLD,
    SHUTDOWN_THRESHOLD,
    check_shuttle,
    process_readings,
    recommend_study_space,
)


async def run_campus_agent() -> None:
    """Run the interactive Smart Campus Management agent."""
    print_header("SMART CAMPUS MANAGEMENT AGENT")
    print_section("Rule-Based Expert System: IF-THEN rules on sensor data")
    print_subsection(
        f"Rules: occupancy={SHUTDOWN_THRESHOLD}% → shutdown AC/lights | "
        f"occupancy>{OVERCROWD_THRESHOLD}% → flag | "
        f"occupancy<{OVERCROWD_THRESHOLD}% & noise≤{QUIET_NOISE_THRESHOLD}dB → quiet space"
    )

    readings = await collect_readings()
    if not readings:
        return

    print_section("Processing Sensor Readings...")
    actions = process_readings(readings)
    if actions:
        print_subsection("Actions Triggered:")
        for action in actions:
            print_kv(action["action"], f"{action['zone']}: {action['reason']}")
    else:
        print_subsection("No actions triggered")

    print_section("Finding Quiet Study Space...")
    quiet = recommend_study_space(readings)
    if quiet:
        q_reading = next((r for r in readings if r.zone == quiet), None)
        if q_reading is not None:
            print_success(
                f"Recommended: {quiet.value} "
                f"(occ={q_reading.occupancy_percent}%, noise={q_reading.noise_level}dB)"
            )
    else:
        print_error("No suitable quiet space found")

    zone_choice = await questionary.select(
        "Check shuttle for zone:",
        choices=[questionary.Choice(z.value, value=z) for z in BuildingZone],
    ).ask_async()
    if zone_choice:
        status = check_shuttle(readings, zone_choice)
        print_kv("Shuttle Status", status)

    print_success("Campus analysis complete")


async def collect_readings() -> list[SensorReading]:
    """Prompt the user to enter sensor telemetry for each campus zone."""
    readings: list[SensorReading] = []
    for zone in BuildingZone:
        console.print()
        occ = await questionary.text(
            f"{zone.value} occupancy % (0-100):",
            default="50",
            validate=validate_int_range(0, 100),
        ).ask_async()
        if occ is None:
            return []

        ac = await questionary.confirm(f"AC on at {zone.value}?", default=True).ask_async()
        if ac is None:
            return []

        lights = await questionary.confirm(f"Lights on at {zone.value}?", default=True).ask_async()
        if lights is None:
            return []

        noise = await questionary.text(
            f"Noise level (dB, 0-150) at {zone.value}:",
            default="40",
            validate=validate_int_range(0, 150),
        ).ask_async()
        if noise is None:
            return []

        shuttle = await questionary.confirm(f"Shuttle available at {zone.value}?", default=False).ask_async()
        if shuttle is None:
            return []

        readings.append(
            SensorReading(
                zone=zone,
                occupancy_percent=int(occ),
                ac_on=ac,
                lights_on=lights,
                noise_level=int(noise),
                shuttle_available=shuttle,
            )
        )
        print_success(f"Added {zone.value}")

    return readings

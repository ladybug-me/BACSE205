import questionary

from ..ui.styles import console, print_header, print_section, print_subsection, print_kv, print_success, print_error
from ..core.models import SensorReading, BuildingZone

SHUTDOWN_THRESHOLD = 0
OVERCROWD_THRESHOLD = 80
QUIET_NOISE_THRESHOLD = 40


async def run_campus_agent():
    print_header("SMART CAMPUS MANAGEMENT AGENT")
    print_section("Rule-Based Expert System: IF-THEN rules on sensor data")
    print_subsection(
        f"Rules: occupancy=0% → shutdown AC/lights | occupancy>{OVERCROWD_THRESHOLD}% → flag | occupancy<{OVERCROWD_THRESHOLD}% & noise≤{QUIET_NOISE_THRESHOLD}dB → quiet space")

    readings = await collect_readings()
    if not readings:
        return

    print_section("Processing Sensor Readings...")
    from .campus_core import process_readings, recommend_study_space, check_shuttle
    actions = process_readings(readings)
    if actions:
        print_subsection("Actions Triggered:")
        for a in actions:
            print_kv(a["action"], f"{a['zone']}: {a['reason']}")
    else:
        print_subsection("No actions triggered")

    print_section("Finding Quiet Study Space...")
    quiet = recommend_study_space(readings)
    if quiet:
        q_reading = next(r for r in readings if r.zone == quiet)
        print_success(
            f"Recommended: {
                quiet.value} (occ={
                q_reading.occupancy_percent}%, noise={
                q_reading.noise_level}dB)")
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
    readings = []
    for zone in BuildingZone:
        console.print()
        occ = await questionary.text(
            f"{zone.value} occupancy % (0-100):",
            default="50",
            validate=lambda x: x.isdigit() and 0 <= int(x) <= 100,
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
            f"Noise level (dB) at {zone.value}:",
            default="40",
            validate=lambda x: x.isdigit() and 0 <= int(x) <= 100,
        ).ask_async()
        if noise is None:
            return []

        shuttle = await questionary.confirm(f"Shuttle available at {zone.value}?", default=False).ask_async()
        if shuttle is None:
            return []

        readings.append(SensorReading(
            zone=zone,
            occupancy_percent=int(occ),
            ac_on=ac,
            lights_on=lights,
            noise_level=int(noise),
            shuttle_available=shuttle,
        ))
        print_success(f"Added {zone.value}")

    return readings

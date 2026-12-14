from typing import Optional
from ..core.models import SensorReading, BuildingZone

SHUTDOWN_THRESHOLD = 0
OVERCROWD_THRESHOLD = 80
QUIET_NOISE_THRESHOLD = 40


def process_readings(readings: list[SensorReading]) -> list[dict]:
    actions = []
    for r in readings:
        if r.occupancy_percent <= SHUTDOWN_THRESHOLD:
            if r.ac_on:
                actions.append({"action": "TURN_OFF_AC", "zone": r.zone.value, "reason": f"{r.zone.value} empty"})
            if r.lights_on:
                actions.append({"action": "TURN_OFF_LIGHTS", "zone": r.zone.value, "reason": f"{r.zone.value} empty"})
        elif r.occupancy_percent > OVERCROWD_THRESHOLD:
            actions.append({"action": "FLAG_OVERCROWDED", "zone": r.zone.value,
                           "reason": f"{r.occupancy_percent}% occupancy"})
    return actions


def recommend_study_space(readings: list[SensorReading]) -> Optional[BuildingZone]:
    candidates = [
        r for r in readings
        if r.occupancy_percent < OVERCROWD_THRESHOLD and r.noise_level <= QUIET_NOISE_THRESHOLD
    ]
    if not candidates:
        return None
    return min(candidates, key=lambda x: x.occupancy_percent).zone


def check_shuttle(readings: list[SensorReading], zone: BuildingZone) -> str:
    for r in readings:
        if r.zone == zone:
            return "Available" if r.shuttle_available else "Not Available"
    return "Unknown zone"

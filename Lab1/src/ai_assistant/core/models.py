import math
from dataclasses import dataclass
from enum import Enum

REG_NO = "25BCE2461"


class BuildingZone(Enum):
    PERIYAR_LIBRARY = "Periyar Library"
    SJT_BLOCK = "SJT Block"
    TT_BLOCK = "TT Block"
    PRP_BLOCK = "PRP Block"


class ProficiencyLevel(Enum):
    BASIC = "Basic"
    INTERMEDIATE = "Intermediate"
    ADVANCED = "Advanced"


@dataclass
class Subject:
    """Represents a study subject with exam urgency metadata."""

    name: str
    difficulty: int
    days_until_exam: int

    def __post_init__(self) -> None:
        self.name = self.name.strip()
        if not self.name:
            raise ValueError("Subject name must not be empty.")
        if not 1 <= self.difficulty <= 5:
            raise ValueError(f"Difficulty must be between 1 and 5, got {self.difficulty}.")
        if self.days_until_exam < 1:
            raise ValueError(f"Days until exam must be at least 1, got {self.days_until_exam}.")

    @property
    def urgency(self) -> float:
        return self.difficulty / max(self.days_until_exam, 1)


@dataclass
class SensorReading:
    """Represents IoT sensor telemetry for a campus building zone."""

    zone: BuildingZone
    occupancy_percent: int
    ac_on: bool
    lights_on: bool
    noise_level: int
    shuttle_available: bool

    def __post_init__(self) -> None:
        if not 0 <= self.occupancy_percent <= 100:
            raise ValueError(
                f"Occupancy percent must be between 0 and 100, got {self.occupancy_percent}."
            )
        if not 0 <= self.noise_level <= 150:
            raise ValueError(f"Noise level must be between 0 and 150 dB, got {self.noise_level}.")


@dataclass
class StudentMetrics:
    """Represents student performance metrics used for proficiency classification."""

    quiz_score: float
    avg_response_time: float

    def __post_init__(self) -> None:
        if not math.isfinite(self.quiz_score) or not 0.0 <= self.quiz_score <= 100.0:
            raise ValueError(f"Quiz score must be finite and between 0 and 100, got {self.quiz_score}.")
        if not math.isfinite(self.avg_response_time) or self.avg_response_time <= 0.0:
            raise ValueError(
                f"Average response time must be finite and > 0, got {self.avg_response_time}."
            )


@dataclass
class TutorContent:
    """Represents level-matched tutoring material."""

    level: ProficiencyLevel
    explanation: str
    example: str
    exercise: str

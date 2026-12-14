from dataclasses import dataclass
from enum import Enum
from typing import Optional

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
    name: str
    difficulty: int
    days_until_exam: int

    @property
    def urgency(self) -> float:
        return self.difficulty / max(self.days_until_exam, 1)

@dataclass
class SensorReading:
    zone: BuildingZone
    occupancy_percent: int
    ac_on: bool
    lights_on: bool
    noise_level: int
    shuttle_available: bool

@dataclass
class StudentMetrics:
    quiz_score: float
    avg_response_time: float

@dataclass
class TutorContent:
    level: ProficiencyLevel
    explanation: str
    example: str
    exercise: str
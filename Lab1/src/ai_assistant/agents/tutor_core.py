"""Pure ML logic for the Adaptive AI Tutoring agent."""

from functools import lru_cache

import numpy as np
from sklearn.tree import DecisionTreeClassifier

from ..core.models import ProficiencyLevel, StudentMetrics, TutorContent

_TRAINING_FEATURES = np.array(
    [
        [20, 120],
        [30, 100],
        [25, 110],
        [50, 70],
        [60, 60],
        [55, 65],
        [85, 30],
        [90, 25],
        [88, 28],
    ],
    dtype=float,
)
_TRAINING_LABELS = np.array([0, 0, 0, 1, 1, 1, 2, 2, 2], dtype=int)
_LEVEL_BY_INDEX = (
    ProficiencyLevel.BASIC,
    ProficiencyLevel.INTERMEDIATE,
    ProficiencyLevel.ADVANCED,
)


@lru_cache(maxsize=1)
def _get_model() -> DecisionTreeClassifier:
    """Train and cache the DecisionTreeClassifier model."""
    model = DecisionTreeClassifier(max_depth=3, random_state=42)
    model.fit(_TRAINING_FEATURES, _TRAINING_LABELS)
    return model


def classify_level(metrics: StudentMetrics) -> ProficiencyLevel:
    """Classify a student's proficiency level from quiz score and response time."""
    model = _get_model()
    features = np.array([[metrics.quiz_score, metrics.avg_response_time]], dtype=float)
    pred = int(model.predict(features)[0])
    return _LEVEL_BY_INDEX[pred]


def get_content(subject: str, level: ProficiencyLevel) -> TutorContent:
    """Return level-matched tutoring content for the given subject."""
    clean_subject = subject.strip()
    if not clean_subject:
        raise ValueError("Subject must not be empty.")

    content_map = {
        ProficiencyLevel.BASIC: TutorContent(
            ProficiencyLevel.BASIC,
            f"{clean_subject} basics: core definitions and fundamental concepts.",
            f"Simple {clean_subject} example with step-by-step walkthrough.",
            f"Practice: 5 basic {clean_subject} problems with hints.",
        ),
        ProficiencyLevel.INTERMEDIATE: TutorContent(
            ProficiencyLevel.INTERMEDIATE,
            f"{clean_subject} intermediate: key algorithms and problem-solving patterns.",
            f"{clean_subject} example applying concepts to realistic scenarios.",
            f"Practice: 5 intermediate {clean_subject} problems requiring analysis.",
        ),
        ProficiencyLevel.ADVANCED: TutorContent(
            ProficiencyLevel.ADVANCED,
            f"{clean_subject} advanced: optimizations, edge cases, and research frontiers.",
            f"Complex {clean_subject} case study with multiple solution approaches.",
            f"Practice: 3 advanced {clean_subject} challenges for deep understanding.",
        ),
    }
    return content_map[level]

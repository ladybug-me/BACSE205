import numpy as np
from sklearn.tree import DecisionTreeClassifier

from ..core.models import StudentMetrics, ProficiencyLevel, TutorContent

_model = None


def _get_model():
    global _model
    if _model is None:
        _model = DecisionTreeClassifier(max_depth=3, random_state=42)
        X = np.array([
            [20, 120], [30, 100], [25, 110],
            [50, 70], [60, 60], [55, 65],
            [85, 30], [90, 25], [88, 28],
        ])
        y = np.array([0, 0, 0, 1, 1, 1, 2, 2, 2])
        _model.fit(X, y)
    return _model


def classify_level(metrics: StudentMetrics) -> ProficiencyLevel:
    model = _get_model()
    pred = model.predict([[metrics.quiz_score, metrics.avg_response_time]])[0]
    return [ProficiencyLevel.BASIC, ProficiencyLevel.INTERMEDIATE, ProficiencyLevel.ADVANCED][int(pred)]


def get_content(subject: str, level: ProficiencyLevel) -> TutorContent:
    content_map = {
        ProficiencyLevel.BASIC: TutorContent(
            ProficiencyLevel.BASIC,
            f"{subject} basics: core definitions and fundamental concepts.",
            f"Simple {subject} example with step-by-step walkthrough.",
            f"Practice: 5 basic {subject} problems with hints."
        ),
        ProficiencyLevel.INTERMEDIATE: TutorContent(
            ProficiencyLevel.INTERMEDIATE,
            f"{subject} intermediate: key algorithms and problem-solving patterns.",
            f"{subject} example applying concepts to realistic scenarios.",
            f"Practice: 5 intermediate {subject} problems requiring analysis."
        ),
        ProficiencyLevel.ADVANCED: TutorContent(
            ProficiencyLevel.ADVANCED,
            f"{subject} advanced: optimizations, edge cases, and research frontiers.",
            f"Complex {subject} case study with multiple solution approaches.",
            f"Practice: 3 advanced {subject} challenges for deep understanding."
        ),
    }
    return content_map[level]

"""Interactive CLI interface for the Adaptive AI Tutoring agent."""

import questionary

from ..core.models import StudentMetrics
from ..core.validation import validate_float_range, validate_non_empty
from ..ui.styles import print_header, print_kv, print_section, print_subsection, print_success
from .tutor_core import classify_level, get_content


async def run_tutor_agent() -> None:
    """Run the interactive Adaptive AI Tutoring agent."""
    print_header("ADAPTIVE AI TUTORING AGENT")
    print_section("ML-Based: DecisionTreeClassifier on (quiz_score, response_time)")
    print_subsection("Training: 9 samples → 3 classes (Basic/Intermediate/Advanced)")
    print_subsection("Output: Level-matched explanation, example, exercise")

    subject = await questionary.text(
        "Subject name:",
        default="Neural Networks",
        validate=validate_non_empty,
    ).ask_async()
    if not subject:
        return
    subject = subject.strip()

    quiz = await questionary.text(
        "Quiz score (0-100):",
        default="50",
        validate=validate_float_range(0.0, 100.0),
    ).ask_async()
    if quiz is None:
        return

    response_time = await questionary.text(
        "Avg response time per question (seconds, >0):",
        default="60",
        validate=validate_float_range(0.0, inclusive_min=False),
    ).ask_async()
    if response_time is None:
        return

    metrics = StudentMetrics(quiz_score=float(quiz), avg_response_time=float(response_time))

    print_section("Classifying Proficiency Level...")
    level = classify_level(metrics)
    content = get_content(subject, level)

    print_success(f"Classified as: {level.value}")
    print_subsection("Content Served:")
    print_kv("Explanation", content.explanation)
    print_kv("Example", content.example)
    print_kv("Exercise", content.exercise)

    print_success("Tutoring session complete")

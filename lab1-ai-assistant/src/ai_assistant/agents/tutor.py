import questionary

from ..ui.styles import console, print_header, print_section, print_subsection, print_kv, print_success, print_error, print_table
from ..core.models import StudentMetrics, ProficiencyLevel

async def run_tutor_agent():
    print_header("ADAPTIVE AI TUTORING AGENT")
    print_section("ML-Based: DecisionTreeClassifier on (quiz_score, response_time)")
    print_subsection("Training: 9 samples → 3 classes (Basic/Intermediate/Advanced)")
    print_subsection("Output: Level-matched explanation, example, exercise")

    subject = await questionary.text("Subject name:", default="Neural Networks").ask_async()
    if not subject:
        return

    quiz = await questionary.text(
        "Quiz score (0-100):",
        default="50",
        validate=lambda x: x.replace(".", "", 1).isdigit() and 0 <= float(x) <= 100,
    ).ask_async()
    if quiz is None:
        return

    response_time = await questionary.text(
        "Avg response time per question (seconds):",
        default="60",
        validate=lambda x: x.replace(".", "", 1).isdigit() and float(x) > 0,
    ).ask_async()
    if response_time is None:
        return

    metrics = StudentMetrics(quiz_score=float(quiz), avg_response_time=float(response_time))

    print_section("Classifying Proficiency Level...")
    from .tutor_core import classify_level, get_content
    level = classify_level(metrics)
    content = get_content(subject, level)

    print_success(f"Classified as: {level.value}")
    print_subsection("Content Served:")
    print_kv("Explanation", content.explanation)
    print_kv("Example", content.example)
    print_kv("Exercise", content.exercise)

    print_success("Tutoring session complete")
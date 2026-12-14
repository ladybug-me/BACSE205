# VIT AI Assistant (BACSE205 Assessment 1)

Modular CLI AI Assistant featuring three domain agents:

- **Study Timetable Recommender**: Rule-based urgency scoring, proportional allocation with per-subject caps, and automatic break insertion.
- **Smart Campus Management**: Rule-based IoT sensor telemetry processor for HVAC/lighting shutdowns, overcrowding alerts, quiet study space recommendations, and shuttle status.
- **Adaptive AI Tutor**: `DecisionTreeClassifier`-based proficiency classifier (`Basic`, `Intermediate`, `Advanced`) serving level-matched content.

## Usage

```bash
uv sync --all-extras
uv run ai-assistant
```

## Testing

```bash
uv run python -m pytest tests/ -v
```

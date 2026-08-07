from __future__ import annotations

import json
from pathlib import Path


WORKOUT_FILE = Path(__file__).resolve().parents[1] / "workouts" / "beginner.json"


def load_workout() -> dict:
    with WORKOUT_FILE.open("r", encoding="utf-8") as file:
        return json.load(file)


def exercise_map(workout: dict) -> dict[str, dict]:
    return {exercise["id"]: exercise for exercise in workout["exercises"]}


def suggested_weight(exercise: dict, recent_sets: list[dict]) -> int:
    if not recent_sets:
        return int(exercise["start_weight"])

    last_weight = max(int(row["weight"] or 0) for row in recent_sets)
    matching_weight_sets = [row for row in recent_sets if int(row["weight"] or 0) == last_weight]
    completed_target = [
        row
        for row in matching_weight_sets
        if int(row["reps"] or 0) >= int(exercise["target_reps"]) and row["completed"]
    ]

    if len(completed_target) >= int(exercise["sets"]):
        return last_weight + 5
    return last_weight


def completion_ratio(log_rows: list[dict]) -> float:
    if not log_rows:
        return 0.0
    completed = sum(1 for row in log_rows if row["completed"])
    return completed / len(log_rows)

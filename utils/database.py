from __future__ import annotations

import sqlite3
from datetime import date, datetime
from pathlib import Path
from typing import Iterable


DB_PATH = Path(__file__).resolve().parents[1] / "data" / "progress.db"


def connect() -> sqlite3.Connection:
    DB_PATH.parent.mkdir(parents=True, exist_ok=True)
    connection = sqlite3.connect(DB_PATH)
    connection.row_factory = sqlite3.Row
    return connection


def ensure_db(workout: dict) -> None:
    with connect() as connection:
        connection.executescript(
            """
            CREATE TABLE IF NOT EXISTS exercises (
                id TEXT PRIMARY KEY,
                name TEXT NOT NULL,
                category TEXT NOT NULL,
                attachment TEXT NOT NULL,
                setup TEXT NOT NULL,
                cue TEXT NOT NULL
            );

            CREATE TABLE IF NOT EXISTS exercise_logs (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                session_date TEXT NOT NULL,
                workout_id TEXT NOT NULL,
                exercise_id TEXT NOT NULL,
                set_number INTEGER NOT NULL,
                target_reps INTEGER NOT NULL,
                reps INTEGER DEFAULT 0,
                weight INTEGER DEFAULT 0,
                completed INTEGER DEFAULT 0,
                created_at TEXT NOT NULL,
                updated_at TEXT NOT NULL,
                UNIQUE(session_date, workout_id, exercise_id, set_number)
            );

            CREATE TABLE IF NOT EXISTS body_weight_logs (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                logged_date TEXT NOT NULL UNIQUE,
                weight REAL NOT NULL,
                created_at TEXT NOT NULL
            );

            CREATE TABLE IF NOT EXISTS profile_settings (
                key TEXT PRIMARY KEY,
                value TEXT NOT NULL,
                updated_at TEXT NOT NULL
            );

            CREATE TABLE IF NOT EXISTS water_logs (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                logged_date TEXT NOT NULL UNIQUE,
                ounces REAL NOT NULL,
                created_at TEXT NOT NULL,
                updated_at TEXT NOT NULL
            );

            CREATE TABLE IF NOT EXISTS workout_overrides (
                session_date TEXT NOT NULL,
                workout_id TEXT NOT NULL,
                mode TEXT NOT NULL,
                updated_at TEXT NOT NULL,
                PRIMARY KEY (session_date, workout_id)
            );
            """
        )

        for exercise in workout["exercises"]:
            connection.execute(
                """
                INSERT INTO exercises (id, name, category, attachment, setup, cue)
                VALUES (?, ?, ?, ?, ?, ?)
                ON CONFLICT(id) DO UPDATE SET
                    name = excluded.name,
                    category = excluded.category,
                    attachment = excluded.attachment,
                    setup = excluded.setup,
                    cue = excluded.cue
                """,
                (
                    exercise["id"],
                    exercise["name"],
                    exercise["category"],
                    exercise["attachment"],
                    exercise["setup"],
                    exercise["cue"],
                ),
            )


def ensure_today_logs(workout: dict, session_date: date) -> None:
    for exercise in workout["exercises"]:
        ensure_exercise_logs(workout["id"], exercise, session_date)


def ensure_exercise_logs(workout_id: str, exercise: dict, session_date: date) -> None:
    now = datetime.utcnow().isoformat(timespec="seconds")
    with connect() as connection:
        for set_number in range(1, int(exercise["sets"]) + 1):
            connection.execute(
                """
                INSERT OR IGNORE INTO exercise_logs (
                    session_date, workout_id, exercise_id, set_number, target_reps,
                    reps, weight, completed, created_at, updated_at
                )
                VALUES (?, ?, ?, ?, ?, 0, ?, 0, ?, ?)
                """,
                (
                    session_date.isoformat(),
                    workout_id,
                    exercise["id"],
                    set_number,
                    exercise["target_reps"],
                    exercise["start_weight"],
                    now,
                    now,
                ),
            )


def rows(query: str, params: Iterable = ()) -> list[dict]:
    with connect() as connection:
        return [dict(row) for row in connection.execute(query, tuple(params)).fetchall()]


def update_set(log_id: int, reps: int, weight: int, completed: bool) -> None:
    with connect() as connection:
        connection.execute(
            """
            UPDATE exercise_logs
            SET reps = ?, weight = ?, completed = ?, updated_at = ?
            WHERE id = ?
            """,
            (reps, weight, int(completed), datetime.utcnow().isoformat(timespec="seconds"), log_id),
        )


def recent_sets(exercise_id: str, before_date: date, limit: int = 12) -> list[dict]:
    return rows(
        """
        SELECT *
        FROM exercise_logs
        WHERE exercise_id = ? AND session_date < ? AND completed = 1
        ORDER BY session_date DESC, set_number ASC
        LIMIT ?
        """,
        (exercise_id, before_date.isoformat(), limit),
    )


def today_logs(workout_id: str, session_date: date) -> list[dict]:
    return rows(
        """
        SELECT *
        FROM exercise_logs
        WHERE workout_id = ? AND session_date = ?
        ORDER BY exercise_id, set_number
        """,
        (workout_id, session_date.isoformat()),
    )


def workout_override(workout_id: str, session_date: date) -> dict | None:
    matches = rows(
        """
        SELECT session_date, workout_id, mode
        FROM workout_overrides
        WHERE workout_id = ? AND session_date = ?
        """,
        (workout_id, session_date.isoformat()),
    )
    return matches[0] if matches else None


def save_workout_override(workout_id: str, session_date: date, mode: str = "manual") -> None:
    with connect() as connection:
        connection.execute(
            """
            INSERT INTO workout_overrides (session_date, workout_id, mode, updated_at)
            VALUES (?, ?, ?, ?)
            ON CONFLICT(session_date, workout_id) DO UPDATE SET
                mode = excluded.mode,
                updated_at = excluded.updated_at
            """,
            (session_date.isoformat(), workout_id, mode, datetime.utcnow().isoformat(timespec="seconds")),
        )


def exercise_history(exercise_id: str | None = None) -> list[dict]:
    params: tuple = ()
    where = ""
    if exercise_id:
        where = "WHERE exercise_id = ?"
        params = (exercise_id,)

    return rows(
        f"""
        SELECT session_date, exercise_id, set_number, reps, weight, completed
        FROM exercise_logs
        {where}
        ORDER BY session_date, exercise_id, set_number
        """,
        params,
    )


def save_body_weight(logged_date: date, weight: float) -> None:
    with connect() as connection:
        connection.execute(
            """
            INSERT INTO body_weight_logs (logged_date, weight, created_at)
            VALUES (?, ?, ?)
            ON CONFLICT(logged_date) DO UPDATE SET weight = excluded.weight
            """,
            (logged_date.isoformat(), weight, datetime.utcnow().isoformat(timespec="seconds")),
        )


def body_weight_history() -> list[dict]:
    return rows("SELECT logged_date, weight FROM body_weight_logs ORDER BY logged_date")


def latest_body_weight() -> dict | None:
    matches = rows(
        """
        SELECT logged_date, weight
        FROM body_weight_logs
        ORDER BY logged_date DESC
        LIMIT 1
        """
    )
    return matches[0] if matches else None


def get_profile() -> dict:
    defaults = {
        "height_inches": "0",
        "age": "0",
        "water_goal_oz": "64",
        "activity_level": "Moderate",
    }
    saved = rows("SELECT key, value FROM profile_settings")
    profile = defaults | {row["key"]: row["value"] for row in saved}
    return {
        "height_inches": float(profile["height_inches"] or 0),
        "age": int(float(profile["age"] or 0)),
        "water_goal_oz": float(profile["water_goal_oz"] or 64),
        "activity_level": profile["activity_level"],
    }


def save_profile(height_inches: float, age: int, water_goal_oz: float, activity_level: str) -> None:
    now = datetime.utcnow().isoformat(timespec="seconds")
    values = {
        "height_inches": str(height_inches),
        "age": str(age),
        "water_goal_oz": str(water_goal_oz),
        "activity_level": activity_level,
    }
    with connect() as connection:
        for key, value in values.items():
            connection.execute(
                """
                INSERT INTO profile_settings (key, value, updated_at)
                VALUES (?, ?, ?)
                ON CONFLICT(key) DO UPDATE SET
                    value = excluded.value,
                    updated_at = excluded.updated_at
                """,
                (key, value, now),
            )


def save_water_log(logged_date: date, ounces: float) -> None:
    now = datetime.utcnow().isoformat(timespec="seconds")
    with connect() as connection:
        connection.execute(
            """
            INSERT INTO water_logs (logged_date, ounces, created_at, updated_at)
            VALUES (?, ?, ?, ?)
            ON CONFLICT(logged_date) DO UPDATE SET
                ounces = excluded.ounces,
                updated_at = excluded.updated_at
            """,
            (logged_date.isoformat(), ounces, now, now),
        )


def water_log(logged_date: date) -> dict | None:
    matches = rows("SELECT logged_date, ounces FROM water_logs WHERE logged_date = ?", (logged_date.isoformat(),))
    return matches[0] if matches else None


def water_history() -> list[dict]:
    return rows("SELECT logged_date, ounces FROM water_logs ORDER BY logged_date")

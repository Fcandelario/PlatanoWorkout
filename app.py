from __future__ import annotations

import importlib
from datetime import date
from pathlib import Path

import pandas as pd
import streamlit as st

import utils.database as database
from utils.workout_engine import completion_ratio, exercise_map, load_workout, suggested_weight


database = importlib.reload(database)
body_weight_history = database.body_weight_history
ensure_db = database.ensure_db
ensure_exercise_logs = database.ensure_exercise_logs
ensure_today_logs = database.ensure_today_logs
exercise_history = database.exercise_history
get_profile = database.get_profile
latest_body_weight = database.latest_body_weight
recent_sets = database.recent_sets
save_body_weight = database.save_body_weight
save_profile = database.save_profile
save_water_log = database.save_water_log
save_workout_override = database.save_workout_override
today_logs = database.today_logs
update_set = database.update_set
water_history = database.water_history
water_log = database.water_log
workout_override = database.workout_override


APP_ROOT = Path(__file__).resolve().parent
PLANTAIN_ICON = APP_ROOT / "assets" / "plantain.svg"

st.set_page_config(page_title="PlatanoWorkout", page_icon=str(PLANTAIN_ICON), layout="wide")


def inject_styles() -> None:
    st.markdown(
        """
        <style>
        :root {
            --plantain: #f2c94c;
            --plantain-deep: #b99219;
            --ink: #f7f1dc;
            --muted: #b8ad91;
            --charcoal: #0d0f0b;
            --panel: #151810;
            --panel-soft: #1d2117;
            --line: rgba(242, 201, 76, .18);
            --leaf: #74a84f;
            --leaf-deep: #2f5d35;
        }

        .stApp {
            background:
                radial-gradient(circle at 18% 8%, rgba(242, 201, 76, .16), transparent 24rem),
                radial-gradient(circle at 82% 12%, rgba(116, 168, 79, .12), transparent 26rem),
                linear-gradient(145deg, #090a07 0%, #11140d 48%, #080907 100%);
            color: var(--ink);
        }

        .block-container {
            padding-top: 1.6rem;
        }

        [data-testid="stSidebar"] {
            background:
                linear-gradient(180deg, rgba(242, 201, 76, .10), transparent 15rem),
                #0a0c08;
            border-right: 1px solid var(--line);
        }

        [data-testid="stSidebar"] * {
            color: var(--ink) !important;
        }

        [data-testid="stSidebar"] h1 {
            color: var(--plantain) !important;
            font-weight: 850;
            letter-spacing: 0;
        }

        [data-testid="stSidebar"] [role="radiogroup"] label {
            border: 1px solid rgba(242, 201, 76, .16);
            border-radius: 8px;
            margin-bottom: .35rem;
            padding: .18rem .4rem;
            background: rgba(255, 255, 255, .035);
        }

        h1, h2, h3 {
            color: var(--ink);
            letter-spacing: 0;
        }

        .hero {
            position: relative;
            overflow: hidden;
            border: 1px solid var(--line);
            border-radius: 8px;
            padding: 1.3rem 1.35rem 1.15rem;
            background:
                linear-gradient(110deg, rgba(242, 201, 76, .14), transparent 42%),
                linear-gradient(145deg, #191d13 0%, #0d100b 100%);
            box-shadow: 0 18px 44px rgba(0, 0, 0, .35);
        }

        .hero:after {
            content: "";
            position: absolute;
            inset: auto 1rem 1rem auto;
            width: 12rem;
            height: 1.6rem;
            border-radius: 999px;
            background: linear-gradient(90deg, rgba(242, 201, 76, .18), rgba(116, 168, 79, .16));
            transform: rotate(-10deg);
        }

        .hero h1,
        .hero p,
        .hero .machine-tag {
            position: relative;
            z-index: 1;
        }

        .hero h1 {
            color: var(--plantain);
            margin: .15rem 0 .35rem;
            font-size: clamp(2rem, 4vw, 3.6rem);
            line-height: .95;
            text-shadow: 0 2px 18px rgba(0, 0, 0, .34);
        }

        .hero p {
            max-width: 60rem;
            color: rgba(247, 241, 220, .88);
            font-size: 1.04rem;
        }

        .metric-strip {
            display: grid;
            grid-template-columns: repeat(3, minmax(0, 1fr));
            gap: .75rem;
            margin: .75rem 0 1rem;
        }

        .metric-card, .exercise-card {
            border: 1px solid var(--line);
            border-radius: 8px;
            background: rgba(21, 24, 16, .88);
            padding: .85rem;
            box-shadow: 0 12px 30px rgba(0, 0, 0, .24);
        }

        .metric-card {
            border-top: 4px solid var(--plantain);
        }

        .metric-card:nth-child(2) {
            border-top-color: var(--leaf);
        }

        .metric-card:nth-child(3) {
            border-top-color: var(--plantain-deep);
        }

        .metric-card strong {
            display: block;
            font-size: 1.55rem;
            line-height: 1.1;
            color: var(--plantain);
        }

        .metric-card span,
        .metric-card small {
            color: var(--muted);
        }

        .machine-tag {
            display: inline-block;
            border: 1px solid rgba(242, 201, 76, .32);
            border-radius: 999px;
            padding: .18rem .58rem;
            background: rgba(242, 201, 76, .10);
            color: var(--plantain);
            font-size: .82rem;
            margin-bottom: .35rem;
            font-weight: 700;
        }

        .exercise-card .machine-tag {
            border-color: rgba(116, 168, 79, .32);
            background: rgba(116, 168, 79, .10);
            color: #a8d67a;
        }

        .exercise-card h3 {
            margin: .1rem 0 .25rem;
            color: var(--ink);
        }

        .exercise-card p {
            color: rgba(247, 241, 220, .82);
        }

        .media-note {
            color: var(--muted);
            font-size: .82rem;
        }

        .cue {
            border-left: 4px solid var(--plantain);
            padding-left: .7rem;
            color: rgba(247, 241, 220, .86);
            background: linear-gradient(90deg, rgba(242, 201, 76, .09), transparent);
        }

        div[data-testid="stProgress"] > div > div > div {
            background: linear-gradient(90deg, var(--leaf), var(--plantain));
        }

        .stButton > button,
        .stDownloadButton > button,
        .stLinkButton > a,
        button[kind="primary"] {
            border: 1px solid rgba(242, 201, 76, .30);
            border-radius: 8px;
            background: linear-gradient(135deg, #2b341d, #151a10);
            color: var(--plantain) !important;
            font-weight: 800;
            box-shadow: 0 8px 20px rgba(0, 0, 0, .28);
        }

        .stButton > button:hover,
        .stLinkButton > a:hover {
            border-color: rgba(242, 201, 76, .55);
            background: linear-gradient(135deg, #3d4a27, #202617);
            color: #ffe07a !important;
        }

        [data-testid="stDataFrame"],
        [data-testid="stMetric"] {
            border: 1px solid var(--line);
            border-radius: 8px;
            overflow: hidden;
            background: rgba(21, 24, 16, .88);
        }

        div[data-baseweb="input"] input,
        div[data-baseweb="select"] > div,
        textarea {
            background-color: #0f120c !important;
            color: var(--ink) !important;
            border-color: rgba(242, 201, 76, .20) !important;
        }

        label, p, span, small, .stCaption, [data-testid="stMarkdownContainer"] {
            color: inherit;
        }

        @media (max-width: 800px) {
            .metric-strip {
                grid-template-columns: 1fr;
            }
        }
        </style>
        """,
        unsafe_allow_html=True,
    )


def machine_media(workout: dict) -> dict:
    return workout.get("machine", {})


def machine_image_path(machine: dict) -> str:
    return str(APP_ROOT / machine["image_path"])


def app_asset_path(path_value: str) -> str:
    return str(APP_ROOT / path_value)


def exercise_image_path(exercise: dict) -> str | None:
    image_path = exercise.get("image_path")
    if not image_path:
        return None
    path = APP_ROOT / image_path
    return str(path) if path.exists() else None


def calculate_bmi(weight_lbs: float | None, height_inches: float | None) -> float | None:
    if not weight_lbs or not height_inches:
        return None
    return (weight_lbs / (height_inches * height_inches)) * 703


def bmi_category(bmi: float | None) -> str:
    if bmi is None:
        return "Add height and weight"
    if bmi < 18.5:
        return "Underweight"
    if bmi < 25:
        return "Normal"
    if bmi < 30:
        return "Overweight"
    return "Obesity range"


def todays_plan(workout: dict, today: date) -> dict | None:
    weekday = today.strftime("%A")
    for item in workout.get("weekly_plan", []):
        if item["day"] == weekday:
            return item
    return None


def is_strength_day(plan: dict | None) -> bool:
    return bool(plan and plan.get("focus") == "Weider Strength")


def header(workout: dict, logs: list[dict], plan: dict | None = None) -> None:
    ratio = completion_ratio(logs)
    completed = sum(1 for row in logs if row["completed"])
    total = len(logs)
    machine = machine_media(workout)
    today_value = f"{completed}/{total}" if total else (plan["focus"] if plan else "No plan")
    today_detail = "sets complete" if total else "scheduled today"
    progress_value = f"{int(ratio * 100)}%" if total else (plan["status"] if plan else "Not set")
    progress_detail = "workout completion" if total else "training plan"
    rest_value = f"{workout['rest_seconds']}s" if total else "No lifts"
    rest_detail = "default between sets" if total else "strength day only"
    st.markdown(
        f"""
        <div class="hero">
            <div class="machine-tag">{machine.get("name", "Weider 2980X")} + Peloton</div>
            <h1>PlatanoWorkout</h1>
            <p>{workout["description"]}</p>
        </div>
        <div class="metric-strip">
            <div class="metric-card"><span>Today</span><strong>{today_value}</strong><small>{today_detail}</small></div>
            <div class="metric-card"><span>Status</span><strong>{progress_value}</strong><small>{progress_detail}</small></div>
            <div class="metric-card"><span>Timer</span><strong>{rest_value}</strong><small>{rest_detail}</small></div>
        </div>
        """,
        unsafe_allow_html=True,
    )
    if total:
        st.progress(ratio)


def render_plan_card(plan: dict | None) -> None:
    if not plan:
        return

    st.subheader("Today's Plan")
    st.markdown(
        f"""
        <div class="exercise-card">
            <div class="machine-tag">{plan["day"]} · {plan["status"]}</div>
            <h3>{plan["focus"]}</h3>
            <p>{plan["details"]}</p>
        </div>
        """,
        unsafe_allow_html=True,
    )


def render_machine_reference(workout: dict) -> None:
    machine = machine_media(workout)
    if not machine:
        return

    st.subheader("Machine Reference")
    st.image(
        machine_image_path(machine),
        caption=f"{machine['name']} · Model {machine['model']}",
        use_container_width=True,
    )


def render_rest_timer(default_seconds: int) -> None:
    st.subheader("Rest Timer")
    if "rest_until" not in st.session_state:
        st.session_state.rest_until = None

    cols = st.columns([1, 1, 2])
    if cols[0].button("Start", use_container_width=True):
        st.session_state.rest_until = pd.Timestamp.utcnow() + pd.Timedelta(seconds=default_seconds)
    if cols[1].button("Clear", use_container_width=True):
        st.session_state.rest_until = None

    if st.session_state.rest_until:
        remaining = int((st.session_state.rest_until - pd.Timestamp.utcnow()).total_seconds())
        st.metric("Remaining", f"{max(remaining, 0)} sec")
        if remaining > 0:
            st.caption("Tap Start again after the next set to reset the timer.")
        else:
            st.success("Rest complete.")


def render_daily_tracker(today: date) -> None:
    profile = get_profile()
    latest_weight = latest_body_weight()
    current_weight = float(latest_weight["weight"]) if latest_weight else None
    bmi = calculate_bmi(current_weight, profile["height_inches"])
    water_today = water_log(today)
    water_goal = profile["water_goal_oz"]
    water_ounces = float(water_today["ounces"]) if water_today else 0.0
    water_ratio = min(water_ounces / water_goal, 1.0) if water_goal else 0.0

    st.subheader("Daily Tracker")
    cols = st.columns(2)
    cols[0].metric("BMI", f"{bmi:.1f}" if bmi else "Set profile", bmi_category(bmi))
    cols[1].metric("Water", f"{water_ounces:.0f} oz", f"Goal {water_goal:.0f} oz")
    st.progress(water_ratio)

    with st.form("water_form"):
        ounces = st.number_input(
            "Water today (oz)",
            min_value=0.0,
            max_value=300.0,
            step=8.0,
            value=water_ounces,
        )
        if st.form_submit_button("Save Water", use_container_width=True):
            save_water_log(today, ounces)
            st.success("Water saved.")


def render_workout_logs(workout: dict, logs: list[dict], today: date, title: str = "Today's Workout") -> None:
    st.subheader(title)
    logged_exercise_ids = {row["exercise_id"] for row in logs}
    for exercise in workout["exercises"]:
        if exercise["id"] not in logged_exercise_ids:
            continue

        exercise_logs = [row for row in logs if row["exercise_id"] == exercise["id"]]
        prior = recent_sets(exercise["id"], today)
        recommendation = suggested_weight(exercise, prior)

        with st.container(border=False):
            image_path = exercise_image_path(exercise)
            if image_path:
                summary_cols = st.columns([0.95, 2.05])
                summary_cols[0].image(
                    image_path,
                    use_container_width=True,
                )
                content = summary_cols[1]
            else:
                content = st

            content.markdown(
                    f"""
                    <div class="exercise-card">
                        <div class="machine-tag">{exercise["category"]} · {exercise.get("station", exercise["attachment"])}</div>
                        <h3>{exercise["name"]}</h3>
                        <p><strong>Attachment:</strong> {exercise["attachment"]}</p>
                        <p>{exercise["setup"]}</p>
                        <p class="cue">{exercise["cue"]}</p>
                    </div>
                    """,
                    unsafe_allow_html=True,
                )

            st.caption(f"Suggested today: {exercise['target_reps']} reps at {recommendation} lbs")
            for log in exercise_logs:
                cols = st.columns([0.9, 1, 1, 1])
                cols[0].markdown(f"Set {log['set_number']}")
                reps = cols[1].number_input(
                    "Reps",
                    min_value=0,
                    max_value=50,
                    value=int(log["reps"] or exercise["target_reps"]),
                    key=f"reps_{log['id']}",
                    label_visibility="visible",
                )
                weight = cols[2].number_input(
                    "Weight (lbs)",
                    min_value=0,
                    max_value=400,
                    step=5,
                    value=int(log["weight"] or recommendation),
                    key=f"weight_{log['id']}",
                    label_visibility="visible",
                )
                completed = cols[3].checkbox(
                    "Done",
                    value=bool(log["completed"]),
                    key=f"done_{log['id']}",
                )
                update_set(log["id"], reps, weight, completed)
            st.divider()


def render_today(workout: dict) -> None:
    today = date.today()
    plan = todays_plan(workout, today)
    override = workout_override(workout["id"], today)
    if is_strength_day(plan):
        ensure_today_logs(workout, today)
    logs = today_logs(workout["id"], today) if is_strength_day(plan) or override else []

    header(workout, logs, plan)
    left, right = st.columns([2.2, 1])

    with left:
        if not is_strength_day(plan) and not logs:
            render_plan_card(plan)
            if plan and plan["focus"] == "Peloton Ride":
                st.info("Peloton ride logging is on the roadmap. For now, use this as the scheduled ride target.")
            else:
                st.info("No Weider strength workout is scheduled today.")

            st.subheader("Make Up Strength Work")
            st.write("Use this if you skipped a Weider day or want to add one exercise today.")
            make_up_options = {exercise["name"]: exercise for exercise in workout["exercises"]}
            selected_names = st.multiselect("Add single exercises", list(make_up_options.keys()))
            cols = st.columns(2)
            if cols[0].button("Add Selected", use_container_width=True, disabled=not selected_names):
                save_workout_override(workout["id"], today)
                for name in selected_names:
                    ensure_exercise_logs(workout["id"], make_up_options[name], today)
                st.rerun()
            if cols[1].button("Start Full Weider Workout", use_container_width=True):
                save_workout_override(workout["id"], today)
                ensure_today_logs(workout, today)
                st.rerun()
        else:
            title = "Today's Workout" if is_strength_day(plan) else "Makeup Workout"
            if not is_strength_day(plan):
                render_plan_card(plan)
                st.info("These exercises were manually added for today.")
            render_workout_logs(workout, logs, today, title)

    with right:
        if is_strength_day(plan) or logs:
            render_plan_card(plan)
            render_machine_reference(workout)
        render_daily_tracker(today)
        if is_strength_day(plan):
            render_rest_timer(workout["rest_seconds"])


def render_history(workout: dict) -> None:
    st.title("History")
    exercises = exercise_map(workout)
    selected = st.selectbox("Exercise", ["All"] + [exercise["name"] for exercise in workout["exercises"]])
    selected_id = None
    for exercise_id, exercise in exercises.items():
        if exercise["name"] == selected:
            selected_id = exercise_id

    history = exercise_history(selected_id)
    if not history:
        st.info("Complete a set to start building history.")
        return

    frame = pd.DataFrame(history)
    frame["exercise"] = frame["exercise_id"].map(lambda value: exercises.get(value, {}).get("name", value))
    frame["reps_display"] = frame["reps"].map(lambda value: f"{int(value)} reps")
    frame["weight_display"] = frame["weight"].map(lambda value: f"{int(value)} lbs")
    frame = frame.rename(
        columns={
            "session_date": "Date",
            "exercise": "Exercise",
            "set_number": "Set",
            "reps_display": "Reps",
            "weight_display": "Weight",
            "completed": "Done",
        }
    )
    st.dataframe(
        frame[["Date", "Exercise", "Set", "Reps", "Weight", "Done"]],
        use_container_width=True,
        hide_index=True,
    )


def render_progress(workout: dict) -> None:
    st.title("Progress")
    exercises = exercise_map(workout)
    history = exercise_history()
    profile = get_profile()

    if history:
        frame = pd.DataFrame(history)
        frame = frame[frame["completed"] == 1].copy()
        frame["exercise"] = frame["exercise_id"].map(lambda value: exercises.get(value, {}).get("name", value))
        bests = frame.groupby(["session_date", "exercise"], as_index=False)["weight"].max()
        bests = bests.rename(columns={"session_date": "Date", "exercise": "Exercise", "weight": "Weight (lbs)"})
        st.line_chart(bests, x="Date", y="Weight (lbs)", color="Exercise")
    else:
        st.info("Complete workouts to unlock strength charts.")

    weights = body_weight_history()
    if weights:
        st.subheader("Body Weight")
        weight_frame = pd.DataFrame(weights)
        weight_frame = weight_frame.rename(columns={"logged_date": "Date", "weight": "Weight (lbs)"})
        st.line_chart(weight_frame, x="Date", y="Weight (lbs)")

        if profile["height_inches"]:
            bmi_frame = weight_frame.copy()
            bmi_frame["BMI"] = bmi_frame["Weight (lbs)"].map(
                lambda value: calculate_bmi(float(value), profile["height_inches"])
            )
            st.subheader("BMI")
            st.line_chart(bmi_frame, x="Date", y="BMI")

    waters = water_history()
    if waters:
        st.subheader("Water")
        water_frame = pd.DataFrame(waters)
        water_frame = water_frame.rename(columns={"logged_date": "Date", "ounces": "Water (oz)"})
        st.line_chart(water_frame, x="Date", y="Water (oz)")


def render_exercises(workout: dict) -> None:
    st.title("Exercise Library")
    machine = machine_media(workout)
    if machine:
        cols = st.columns([1, 1.25])
        cols[0].image(machine_image_path(machine), caption="Weider 2980 X station map", use_container_width=True)
        cols[1].markdown(
            f"""
            <div class="exercise-card">
                <div class="machine-tag">{machine["model"]}</div>
                <h3>{machine["name"]}</h3>
                <p>{machine["media_note"]}</p>
            </div>
            """,
            unsafe_allow_html=True,
        )
        st.divider()

        manual_pages = machine.get("manual_pages", [])
        if manual_pages:
            with st.expander("Exercise chart photos"):
                page_cols = st.columns(2)
                for index, page_path in enumerate(manual_pages):
                    page_cols[index % 2].image(
                        app_asset_path(page_path),
                        caption=f"Manual page {index + 1}",
                        use_container_width=True,
                    )
            st.divider()

    for exercise in workout["exercises"]:
        image_path = exercise_image_path(exercise)
        if image_path:
            cols = st.columns([0.85, 2.15])
            cols[0].image(image_path, caption=exercise.get("station", exercise["attachment"]), use_container_width=True)
            content = cols[1]
        else:
            content = st

        content.markdown(
                f"""
                <div class="exercise-card">
                    <div class="machine-tag">{exercise["category"]} · {exercise.get("station", exercise["attachment"])}</div>
                    <h3>{exercise["name"]}</h3>
                    <p><strong>Attachment:</strong> {exercise["attachment"]}</p>
                    <p>{exercise["setup"]}</p>
                    <p class="cue">{exercise["cue"]}</p>
                </div>
                """,
                unsafe_allow_html=True,
            )
        st.write("")


def render_health_wellness() -> None:
    st.title("Health & Wellness")
    profile = get_profile()
    today = date.today()

    st.subheader("Profile")
    current_feet = int(profile["height_inches"] // 12) if profile["height_inches"] else 5
    current_inches = int(profile["height_inches"] % 12) if profile["height_inches"] else 8
    with st.form("profile_form"):
        cols = st.columns(2)
        height_feet = cols[0].number_input("Height (ft)", min_value=3, max_value=8, value=current_feet, step=1)
        height_inches = cols[1].number_input("Height (in)", min_value=0, max_value=11, value=current_inches, step=1)
        age = st.number_input("Age", min_value=0, max_value=120, value=profile["age"], step=1)
        activity_level = st.selectbox(
            "Activity level",
            ["Low", "Moderate", "High"],
            index=["Low", "Moderate", "High"].index(profile["activity_level"])
            if profile["activity_level"] in ["Low", "Moderate", "High"]
            else 1,
        )
        water_goal = st.number_input(
            "Daily water goal (oz)",
            min_value=0.0,
            max_value=300.0,
            step=8.0,
            value=profile["water_goal_oz"],
        )
        if st.form_submit_button("Save Profile", use_container_width=True):
            total_height = (height_feet * 12) + height_inches
            save_profile(total_height, age, water_goal, activity_level)
            st.success("Profile saved.")

    latest_weight = latest_body_weight()
    bmi = calculate_bmi(float(latest_weight["weight"]), profile["height_inches"]) if latest_weight else None
    st.subheader("Current Calculations")
    cols = st.columns(3)
    cols[0].metric("Height", f"{int(profile['height_inches'] // 12)} ft {int(profile['height_inches'] % 12)} in" if profile["height_inches"] else "Not set")
    cols[1].metric("Latest weight", f"{float(latest_weight['weight']):.1f} lbs" if latest_weight else "Not set")
    cols[2].metric("BMI", f"{bmi:.1f}" if bmi else "Not ready", bmi_category(bmi))

    st.subheader("Body Weight")
    with st.form("body_weight_form"):
        logged_date = st.date_input("Date", value=today)
        weight = st.number_input(
            "Weight (lbs)",
            min_value=0.0,
            max_value=600.0,
            step=0.1,
            value=float(latest_weight["weight"]) if latest_weight else 0.0,
        )
        if st.form_submit_button("Save Weight", use_container_width=True):
            save_body_weight(logged_date, weight)
            st.success("Weight saved.")

    weights = body_weight_history()
    if weights:
        weight_frame = pd.DataFrame(weights).rename(columns={"logged_date": "Date", "weight": "Weight (lbs)"})
        st.line_chart(weight_frame, x="Date", y="Weight (lbs)")


def render_roadmap(workout: dict) -> None:
    st.title("Roadmap")
    st.markdown(
        """
        Peloton is part of the weekly plan first: the app tells you which days to ride and what kind of ride to do.
        Ride history/import is a later milestone after the basic schedule and manual tracking are solid.
        """
    )

    st.subheader("Weekly Training Plan")
    plan = workout.get("weekly_plan", [])
    if plan:
        plan_frame = pd.DataFrame(plan).rename(
            columns={"day": "Day", "focus": "Focus", "details": "Plan", "status": "Status"}
        )
        st.dataframe(plan_frame[["Day", "Focus", "Plan", "Status"]], use_container_width=True, hide_index=True)

    st.subheader("Product Roadmap")
    for milestone in workout.get("roadmap", []):
        with st.expander(f"{milestone['version']} · {milestone['title']} · {milestone['status']}", expanded=milestone["status"] in ["Current", "In progress"]):
            for item in milestone["items"]:
                st.write(f"- {item}")


def render_settings() -> None:
    st.title("Settings")
    st.write("Local database location:")
    st.code("data/progress.db")
    st.write("Recommended iPad launch command:")
    st.code("streamlit run app.py")
    workout = load_workout()
    machine = machine_media(workout)
    if machine:
        st.subheader("Machine")
        st.write(f"{machine['name']} · Model `{machine['model']}`")
        st.write(machine["media_note"])
    st.caption("This v0.1 build is single-user and local-first. Authentication and cloud sync belong in a later milestone.")


def main() -> None:
    inject_styles()
    workout = load_workout()
    ensure_db(workout)

    st.sidebar.title("PlatanoWorkout")
    page = st.sidebar.radio(
        "View",
        ["Today", "Roadmap", "Health & Wellness", "History", "Progress", "Exercises", "Settings"],
    )

    if page == "Today":
        render_today(workout)
    elif page == "Roadmap":
        render_roadmap(workout)
    elif page == "Health & Wellness":
        render_health_wellness()
    elif page == "History":
        render_history(workout)
    elif page == "Progress":
        render_progress(workout)
    elif page == "Exercises":
        render_exercises(workout)
    else:
        render_settings()


if __name__ == "__main__":
    main()

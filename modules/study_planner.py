"""Module 8B: Personalized Weekly Study Planner & Exportable Schedule."""

from typing import Any, Dict, List

import pandas as pd


def build_weekly_study_plan(student_input: Dict[str, Any]) -> Dict[str, Any]:
    """
    Create a structured weekly study schedule, daily targets, revision slots,
    break schedule, and weekly goals tailored to student habits.
    """
    study = student_input.get("study_hours", "1–2")
    revision = int(student_input.get("revision_frequency", 3))
    part_time = student_input.get("part_time_job", "No")
    mobile = student_input.get("mobile_usage", "2–4")

    if study == "Under 1":
        daily_target_hrs = 1.5
        block_desc = "Two 45-min focused blocks"
    elif study == "1–2":
        daily_target_hrs = 2.5
        block_desc = "Two 60-min + one 30-min block"
    elif study == "2–4":
        daily_target_hrs = 3.5
        block_desc = "Three 60-min + one 30-min block"
    else:
        daily_target_hrs = 4.5
        block_desc = "Four 60-min + one 30-min block"

    if part_time == "Yes":
        evening_slot = "8:00 PM – 9:30 PM (Post-work focused study)"
    else:
        evening_slot = "6:30 PM – 8:30 PM (Core subject deep work)"

    schedule_rows: List[Dict[str, str]] = [
        {
            "Day": "Monday",
            "Core Study Block": evening_slot,
            "Revision Slot": "15 min same-day lecture recap",
            "Break & Wellness": "10 min break every 50 min; no screens 30 min pre-sleep",
            "Focus Goal": "Core Subject 1 — Concepts & Notes",
        },
        {
            "Day": "Tuesday",
            "Core Study Block": evening_slot,
            "Revision Slot": "20 min flashcards / key formulas",
            "Break & Wellness": "10 min walk / stretch between blocks",
            "Focus Goal": "Core Subject 2 — Practical / Coding / Problem Solving",
        },
        {
            "Day": "Wednesday",
            "Core Study Block": evening_slot,
            "Revision Slot": "30 min mid-week cumulative review",
            "Break & Wellness": "10 min hydration & eye rest",
            "Focus Goal": "Lab / Assignment Completion + Doubt Listing",
        },
        {
            "Day": "Thursday",
            "Core Study Block": evening_slot,
            "Revision Slot": "20 min active recall quiz",
            "Break & Wellness": "Phone in Do-Not-Disturb during study blocks",
            "Focus Goal": "Core Subject 3 — Theory & Case Studies",
        },
        {
            "Day": "Friday",
            "Core Study Block": evening_slot,
            "Revision Slot": "25 min weak-topic reinforcement",
            "Break & Wellness": "15 min unwind after final block",
            "Focus Goal": "Previous Year Questions & Numerical Practice",
        },
        {
            "Day": "Saturday",
            "Core Study Block": "10:00 AM – 12:30 PM (Morning deep work)",
            "Revision Slot": "45 min mock test / timed practice",
            "Break & Wellness": "Afternoon rest & social/hobby recharge",
            "Focus Goal": "Weekly Mock Assessment & Error Analysis",
        },
        {
            "Day": "Sunday",
            "Core Study Block": "10:30 AM – 12:00 PM (Light planning)",
            "Revision Slot": "45 min full-week summary sheet",
            "Break & Wellness": "Full evening off for sleep & recovery",
            "Focus Goal": "Organize next week's syllabus & target checklist",
        },
    ]

    weekly_goals = [
        f"Complete {daily_target_hrs} hrs/day target ({block_desc}).",
        "Attend all scheduled lectures & labs to stay above 75% attendance.",
        "Finish at least 2 spaced-repetition revision sessions before Sunday.",
    ]
    if revision <= 2:
        weekly_goals.append("Write a 1-page summary sheet at the end of every chapter.")
    if mobile in {"4–6", "Over 6 hours"}:
        weekly_goals.append("Keep recreational mobile time under 2 hrs/day on weekdays.")

    return {
        "daily_target_hours": daily_target_hrs,
        "block_structure": block_desc,
        "break_rule": "50 min study / 10 min break (Pomodoro-adapted); 7+ hrs nightly sleep.",
        "weekly_goals": weekly_goals,
        "schedule_df": pd.DataFrame(schedule_rows),
    }


def schedule_to_markdown(plan: Dict[str, Any]) -> str:
    """Convert weekly study plan into a clean downloadable Markdown document."""
    lines = [
        "# Personalized Weekly Study Plan",
        "",
        f"- **Daily Study Target:** {plan['daily_target_hours']} hours/day ({plan['block_structure']})",
        f"- **Break Rule:** {plan['break_rule']}",
        "",
        "## Weekly Goals",
    ]
    for g in plan["weekly_goals"]:
        lines.append(f"- {g}")
    lines.extend(["", "## Weekly Schedule", ""])

    df = plan["schedule_df"]
    for _, row in df.iterrows():
        lines.append(f"### {row['Day']}")
        lines.append(f"- **Core Study Block:** {row['Core Study Block']}")
        lines.append(f"- **Revision Slot:** {row['Revision Slot']}")
        lines.append(f"- **Break & Wellness:** {row['Break & Wellness']}")
        lines.append(f"- **Focus Goal:** {row['Focus Goal']}")
        lines.append("")
    return "\n".join(lines)

"""Module 8A: Personalized Supportive Study Recommendations (Rule-Based, No External LLM)."""

from typing import Any, Dict, List


def generate_recommendations(student_input: Dict[str, Any]) -> List[Dict[str, str]]:
    """
    Generate supportive, actionable recommendations based on self-assessment inputs.
    """
    recs: List[Dict[str, str]] = []

    study = student_input.get("study_hours", "1–2")
    attendance = student_input.get("attendance", "75–90%")
    sleep = student_input.get("sleep_hours", "6–8")
    mobile = student_input.get("mobile_usage", "2–4")
    revision = int(student_input.get("revision_frequency", 3))
    motivation = int(student_input.get("motivation", 3))
    family = int(student_input.get("family_support", 3))

    if study in {"Under 1", "1–2"}:
        recs.append(
            {
                "area": "Self-Study Routine",
                "priority": "High",
                "recommendation": (
                    "Gradually build up to 2–3 hours of focused daily self-study using "
                    "two 50-minute deep-work blocks with 10-minute breaks."
                ),
            }
        )
    else:
        recs.append(
            {
                "area": "Self-Study Routine",
                "priority": "Maintain",
                "recommendation": (
                    "Your daily self-study commitment is strong. Focus on active recall "
                    "and solving previous semester question papers."
                ),
            }
        )

    if attendance in {"Below 60%", "60–75%", "Not sure"}:
        recs.append(
            {
                "area": "Class Attendance",
                "priority": "High",
                "recommendation": (
                    "Aim for 75%+ lecture attendance. Regular attendance helps capture "
                    "lab instructions, internal assessment cues, and faculty explanations."
                ),
            }
        )

    if sleep in {"Under 5", "5–6"}:
        recs.append(
            {
                "area": "Sleep & Recovery",
                "priority": "High",
                "recommendation": (
                    "Prioritize 6.5–8 hours of sleep per night. Memory consolidation "
                    "and sustained focus drop sharply with chronic sleep debt."
                ),
            }
        )
    elif sleep == "Over 8 hours":
        recs.append(
            {
                "area": "Sleep & Schedule Balance",
                "priority": "Moderate",
                "recommendation": (
                    "Keep a consistent wake-up time so sleep stays restorative without "
                    "cutting into morning study blocks."
                ),
            }
        )

    if mobile in {"4–6", "Over 6 hours"}:
        recs.append(
            {
                "area": "Digital Focus",
                "priority": "High",
                "recommendation": (
                    "Reduce non-academic mobile/social media time during study hours by "
                    "keeping your phone in another room or using Focus/Do Not Disturb mode."
                ),
            }
        )

    if revision <= 2:
        recs.append(
            {
                "area": "Revision Habit",
                "priority": "High",
                "recommendation": (
                    "Adopt a spaced-repetition cadence: review class notes within 24 hours, "
                    "again on day 7, and summarize key concepts every Sunday."
                ),
            }
        )

    if motivation <= 2:
        recs.append(
            {
                "area": "Motivation & Momentum",
                "priority": "Moderate",
                "recommendation": (
                    "Break large syllabus units into small daily checklists and study with "
                    "a peer or accountability partner twice a week."
                ),
            }
        )

    if family <= 2:
        recs.append(
            {
                "area": "Study Environment",
                "priority": "Moderate",
                "recommendation": (
                    "If home distractions make studying difficult, use your college library "
                    "or a quiet study room for 1–2 hours right after classes."
                ),
            }
        )

    return recs

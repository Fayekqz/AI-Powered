"""Central configuration and domain constants for the Student Success Intelligence System."""

import os
from pathlib import Path
from dotenv import load_dotenv

BASE_DIR = Path(__file__).resolve().parent.parent
load_dotenv(BASE_DIR / ".env")

APP_NAME = "Student Success Intelligence System"
APP_SHORT_NAME = "SSIS Analytics"
APP_TAGLINE = "Understand Performance. Predict Potential. Improve Success."
APP_SUBTITLE = "MCA Academic Project — Student Performance Analysis Dashboard for Students"

DATA_DIR = Path(os.getenv("DATA_DIR", BASE_DIR / "data"))
if not DATA_DIR.is_absolute():
    DATA_DIR = BASE_DIR / DATA_DIR

MODEL_DIR = Path(os.getenv("MODEL_DIR", BASE_DIR / "models"))
if not MODEL_DIR.is_absolute():
    MODEL_DIR = BASE_DIR / MODEL_DIR

DATABASE_PATH = Path(os.getenv("DATABASE_PATH", BASE_DIR / "data" / "student_success.db"))
if not DATABASE_PATH.is_absolute():
    DATABASE_PATH = BASE_DIR / DATABASE_PATH

RESEARCHER_USERNAME = os.getenv("RESEARCHER_USERNAME", "researcher")
RESEARCHER_PASSWORD = os.getenv("RESEARCHER_PASSWORD", "changeme123!")

MIN_SUBGROUP_SIZE = int(os.getenv("MIN_SUBGROUP_SIZE", "5"))
MIN_TRAINING_RECORDS = int(os.getenv("MIN_TRAINING_RECORDS", "20"))
SMALL_DATASET_WARNING_THRESHOLD = 60
PASS_THRESHOLD_DEFAULT = 40.0
RANDOM_STATE = 42

# Default performance category thresholds (configurable in UI)
DEFAULT_HIGH_THRESHOLD = 75.0
DEFAULT_MODERATE_THRESHOLD = 55.0

# Survey schema: exact 17 questions from the MCA project synopsis
SURVEY_QUESTIONS = [
    {
        "id": "course",
        "number": 1,
        "label": "Course",
        "type": "select",
        "options": ["MCA", "BCA", "BSc", "BCom", "BA", "Other"],
        "required": True,
        "help": "Select your current degree programme.",
    },
    {
        "id": "year_of_study",
        "number": 2,
        "label": "Year of study",
        "type": "select",
        "options": ["1st", "2nd", "3rd", "4th"],
        "required": True,
        "help": "Select your current academic year.",
    },
    {
        "id": "gender",
        "number": 3,
        "label": "Gender (optional)",
        "type": "select",
        "options": ["Male", "Female", "Prefer not to say"],
        "required": False,
        "help": "Optional demographic field used only for aggregate fairness & pattern analysis.",
    },
    {
        "id": "living_arrangement",
        "number": 4,
        "label": "Where do you live?",
        "type": "select",
        "options": ["With family", "Hostel", "PG or rented room"],
        "required": True,
        "help": "Current accommodation during the semester.",
    },
    {
        "id": "travel_time",
        "number": 5,
        "label": "Daily travel time to college",
        "type": "select",
        "options": ["Under 30 min", "30–60 min", "1–2 hours", "Over 2 hours"],
        "required": True,
        "help": "Total daily commute time (to and from college).",
    },
    {
        "id": "attendance",
        "number": 6,
        "label": "Average attendance",
        "type": "select",
        "options": ["Below 60%", "60–75%", "75–90%", "Above 90%", "Not sure"],
        "required": True,
        "help": "Approximate class attendance percentage. 'Not sure' is handled as missing data.",
    },
    {
        "id": "study_hours",
        "number": 7,
        "label": "Self-study hours per day",
        "type": "select",
        "options": ["Under 1", "1–2", "2–4", "Over 4"],
        "required": True,
        "help": "Average daily self-study hours outside lectures.",
    },
    {
        "id": "sleep_hours",
        "number": 8,
        "label": "Average sleep per night",
        "type": "select",
        "options": ["Under 5", "5–6", "6–8", "Over 8 hours"],
        "required": True,
        "help": "Typical nightly sleep duration.",
    },
    {
        "id": "mobile_usage",
        "number": 9,
        "label": "Mobile or social media time per day",
        "type": "select",
        "options": ["Under 2", "2–4", "4–6", "Over 6 hours"],
        "required": True,
        "help": "Approximate non-academic smartphone or social media screen time.",
    },
    {
        "id": "part_time_job",
        "number": 10,
        "label": "Part-time job",
        "type": "select",
        "options": ["Yes", "No"],
        "required": True,
        "help": "Whether you currently work a part-time job alongside studies.",
    },
    {
        "id": "coaching_tuition",
        "number": 11,
        "label": "Coaching or tuition",
        "type": "select",
        "options": ["Yes", "No"],
        "required": True,
        "help": "Whether you attend external coaching or tuition classes.",
    },
    {
        "id": "reliable_internet",
        "number": 12,
        "label": "Reliable internet for studies",
        "type": "select",
        "options": ["Yes", "Sometimes", "No"],
        "required": True,
        "help": "Availability of dependable internet access for academic work.",
    },
    {
        "id": "family_support",
        "number": 13,
        "label": "Family support for studies",
        "type": "likert",
        "options": [1, 2, 3, 4, 5],
        "required": True,
        "help": "1 = Very low support, 5 = Very strong support.",
    },
    {
        "id": "revision_frequency",
        "number": 14,
        "label": "How regularly do you revise?",
        "type": "likert",
        "options": [1, 2, 3, 4, 5],
        "required": True,
        "help": "1 = Rarely / only before exams, 5 = Very regularly.",
    },
    {
        "id": "motivation",
        "number": 15,
        "label": "Motivation to study",
        "type": "likert",
        "options": [1, 2, 3, 4, 5],
        "required": True,
        "help": "1 = Very low motivation, 5 = Very high motivation.",
    },
    {
        "id": "scholarship",
        "number": 16,
        "label": "Scholarship or fee concession (optional)",
        "type": "select",
        "options": ["Yes", "No", "Prefer not to say"],
        "required": False,
        "help": "Optional financial-aid indicator.",
    },
    {
        "id": "percentage",
        "number": 17,
        "label": "Percentage in last semester or exam",
        "type": "number",
        "min": 0.0,
        "max": 100.0,
        "required": True,
        "help": "Enter a value between 0 and 100.",
    },
]

SURVEY_COLUMNS = [q["id"] for q in SURVEY_QUESTIONS]

# Numerical midpoint conversions for ordinal/range responses
STUDY_HOURS_MAP = {
    "Under 1": 0.5,
    "1–2": 1.5,
    "1-2": 1.5,
    "2–4": 3.0,
    "2-4": 3.0,
    "Over 4": 5.0,
}

ATTENDANCE_MAP = {
    "Below 60%": 50.0,
    "60–75%": 67.5,
    "60-75%": 67.5,
    "75–90%": 82.5,
    "75-90%": 82.5,
    "Above 90%": 95.0,
    "Not sure": None,
}

SLEEP_HOURS_MAP = {
    "Under 5": 4.5,
    "5–6": 5.5,
    "5-6": 5.5,
    "6–8": 7.0,
    "6-8": 7.0,
    "Over 8 hours": 8.5,
    "Over 8": 8.5,
}

MOBILE_USAGE_MAP = {
    "Under 2": 1.0,
    "2–4": 3.0,
    "2-4": 3.0,
    "4–6": 5.0,
    "4-6": 5.0,
    "Over 6 hours": 7.0,
    "Over 6": 7.0,
}

TRAVEL_TIME_MAP = {
    "Under 30 min": 0.25,
    "30–60 min": 0.75,
    "30-60 min": 0.75,
    "1–2 hours": 1.5,
    "1-2 hours": 1.5,
    "Over 2 hours": 2.5,
}

INTERNET_MAP = {"Yes": 2, "Sometimes": 1, "No": 0}
BINARY_MAP = {"Yes": 1, "No": 0}
YEAR_MAP = {"1st": 1, "2nd": 2, "3rd": 3, "4th": 4}

# Design tokens for Plotly & UI consistency
PALETTE = {
    "navy": "#0F172A",
    "navy_mid": "#1E293B",
    "indigo": "#4F46E5",
    "purple": "#7C3AED",
    "violet": "#8B5CF6",
    "blue": "#3B82F6",
    "emerald": "#10B981",
    "amber": "#F59E0B",
    "rose": "#F43F5E",
    "slate_900": "#0F172A",
    "slate_600": "#475569",
    "slate_400": "#94A3B8",
    "slate_200": "#E2E8F0",
    "bg_light": "#F8FAFC",
    "card_bg": "#FFFFFF",
}

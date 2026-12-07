"""Anonymous 17-Question Student Survey Page."""

import streamlit as st

from config.settings import SURVEY_QUESTIONS
from modules.survey import submit_survey_response
from pages.ui_components import render_page_header


def render_survey_page() -> None:
    """Render the multi-section anonymous 17-question student survey."""
    render_page_header(
        "Anonymous Student Survey",
        "17-question academic & lifestyle questionnaire from the MCA project synopsis.",
        badge_text="100% Anonymous",
    )

    st.info(
        "**How Your Data Is Used:** Your responses are collected voluntarily and anonymously "
        "(we never ask for your name, email, phone number, or roll number). Aggregate patterns "
        "help researchers understand factors associated with student performance."
    )

    # Progress indicator across 3 logical sections
    step = st.session_state.get("survey_section", 1)
    st.progress(step / 3.0, text=f"Survey Section {step} of 3")

    with st.form("student_survey_form", clear_on_submit=False):
        st.subheader("Section 1: Academic & Living Context (Questions 1–5)")
        s1_c1, s1_c2 = st.columns(2)
        with s1_c1:
            course = st.selectbox("1. Course *", SURVEY_QUESTIONS[0]["options"])
            year_of_study = st.selectbox("2. Year of study *", SURVEY_QUESTIONS[1]["options"])
            gender = st.selectbox("3. Gender (optional)", SURVEY_QUESTIONS[2]["options"])
        with s1_c2:
            living_arrangement = st.selectbox("4. Where do you live? *", SURVEY_QUESTIONS[3]["options"])
            travel_time = st.selectbox("5. Daily travel time to college *", SURVEY_QUESTIONS[4]["options"])

        st.divider()
        st.subheader("Section 2: Study Habits, Lifestyle & Support (Questions 6–12)")
        s2_c1, s2_c2 = st.columns(2)
        with s2_c1:
            attendance = st.selectbox("6. Average attendance *", SURVEY_QUESTIONS[5]["options"])
            study_hours = st.selectbox("7. Self-study hours per day *", SURVEY_QUESTIONS[6]["options"])
            sleep_hours = st.selectbox("8. Average sleep per night *", SURVEY_QUESTIONS[7]["options"])
            mobile_usage = st.selectbox("9. Mobile or social media time per day *", SURVEY_QUESTIONS[8]["options"])
        with s2_c2:
            part_time_job = st.radio("10. Part-time job *", SURVEY_QUESTIONS[9]["options"], horizontal=True)
            coaching_tuition = st.radio("11. Coaching or tuition *", SURVEY_QUESTIONS[10]["options"], horizontal=True)
            reliable_internet = st.selectbox("12. Reliable internet for studies *", SURVEY_QUESTIONS[11]["options"])

        st.divider()
        st.subheader("Section 3: Self-Assessment & Academic Outcome (Questions 13–17)")
        s3_c1, s3_c2 = st.columns(2)
        with s3_c1:
            family_support = st.slider("13. Family support for studies (1–5) *", 1, 5, 4)
            revision_frequency = st.slider("14. How regularly do you revise? (1–5) *", 1, 5, 3)
            motivation = st.slider("15. Motivation to study (1–5) *", 1, 5, 4)
        with s3_c2:
            scholarship = st.selectbox("16. Scholarship or fee concession (optional)", SURVEY_QUESTIONS[15]["options"])
            percentage = st.number_input(
                "17. Percentage in last semester or exam (0–100) *",
                min_value=0.0,
                max_value=100.0,
                value=70.0,
                step=0.5,
            )

        consent_voluntary = st.checkbox(
            "I confirm that I am submitting this anonymous survey voluntarily.",
            value=True,
        )

        submitted = st.form_submit_button("Submit Anonymous Survey", type="primary")
        if submitted:
            if not consent_voluntary:
                st.error("Please confirm voluntary submission before submitting.")
            else:
                payload = {
                    "course": course,
                    "year_of_study": year_of_study,
                    "gender": gender,
                    "living_arrangement": living_arrangement,
                    "travel_time": travel_time,
                    "attendance": attendance,
                    "study_hours": study_hours,
                    "sleep_hours": sleep_hours,
                    "mobile_usage": mobile_usage,
                    "part_time_job": part_time_job,
                    "coaching_tuition": coaching_tuition,
                    "reliable_internet": reliable_internet,
                    "family_support": family_support,
                    "revision_frequency": revision_frequency,
                    "motivation": motivation,
                    "scholarship": scholarship,
                    "percentage": percentage,
                }
                ok, errors, anon_id = submit_survey_response(payload)
                if ok:
                    st.session_state["survey_section"] = 3
                    st.session_state["student_profile"] = {k: v for k, v in payload.items() if k != "percentage"}
                    st.success(
                        f"Thank you! Your anonymous survey has been recorded with ID **{anon_id}**."
                    )
                    st.balloons()
                else:
                    for err in errors:
                        st.error(err)

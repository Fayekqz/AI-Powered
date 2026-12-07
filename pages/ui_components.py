"""Reusable SaaS UI components, Plotly styling, and researcher authentication helpers."""

from typing import Any, Dict, Optional
import pandas as pd
import plotly.graph_objects as go
import streamlit as st

from config.settings import PALETTE, SURVEY_QUESTIONS
from database.repositories import SurveyRepository, UserRepository


def render_page_header(title: str, subtitle: str, badge_text: Optional[str] = None) -> None:
    """Render a consistent SaaS page header banner."""
    badge_html = f'<span class="badge badge-indigo">{badge_text}</span>' if badge_text else ""
    st.markdown(
        f"""
        <div class="page-header">
            <div>
                <h1>{title}</h1>
                <p>{subtitle}</p>
            </div>
            <div>{badge_html}</div>
        </div>
        """,
        unsafe_allow_html=True,
    )


def render_kpi_card(
    label: str,
    value: str,
    subtext: str = "",
    accent: str = "indigo",
) -> None:
    """Render a single styled KPI metric card."""
    st.markdown(
        f"""
        <div class="kpi-card kpi-accent-{accent}">
            <div class="kpi-label">{label}</div>
            <div class="kpi-value">{value}</div>
            <div class="kpi-sub">{subtext}</div>
        </div>
        """,
        unsafe_allow_html=True,
    )


def render_chart_insight(text: str) -> None:
    """Render a plain-language non-causal insight callout beneath a chart."""
    st.markdown(f'<div class="chart-insight">{text}</div>', unsafe_allow_html=True)


def render_empty_state(title: str, message: str) -> None:
    """Render a clean empty-state card."""
    st.markdown(
        f"""
        <div class="empty-state">
            <h3>{title}</h3>
            <p>{message}</p>
        </div>
        """,
        unsafe_allow_html=True,
    )


def apply_plotly_theme(fig: go.Figure, height: int = 360) -> go.Figure:
    """Apply consistent EdTech SaaS styling to all Plotly charts."""
    fig.update_layout(
        template="plotly_white",
        height=height,
        margin=dict(l=24, r=24, t=42, b=28),
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(248,250,252,0.6)",
        font=dict(family="Inter, sans-serif", size=12, color=PALETTE["slate_900"]),
        title_font=dict(size=14, color=PALETTE["slate_900"]),
        legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="right", x=1),
    )
    fig.update_xaxes(showgrid=False, linecolor=PALETTE["slate_200"])
    fig.update_yaxes(gridcolor="#E2E8F0", zeroline=False)
    return fig


def get_active_dataset() -> pd.DataFrame:
    """Fetch dataset from SQLite respecting the researcher's synthetic-data toggle."""
    include_syn = st.session_state.get("include_synthetic_demo", True)
    repo = SurveyRepository()
    return repo.fetch_dataframe(include_synthetic=include_syn)


def is_researcher_authenticated() -> bool:
    """Check if a researcher is currently signed in."""
    return bool(st.session_state.get("researcher_user"))


def render_researcher_auth_gate(feature_name: str = "this researcher module") -> bool:
    """
    Protect researcher-only pages/actions. Returns True if authenticated,
    otherwise renders a clean sign-in card and returns False.
    """
    if is_researcher_authenticated():
        return True

    st.markdown(
        f"""
        <div class="saas-card">
            <h3>Researcher Access Required</h3>
            <p style="color:#475569;font-size:0.92rem;">
                Please sign in with your researcher credentials to access <b>{feature_name}</b>.
                Aggregate analytics and dataset management are restricted to authorised researchers.
            </p>
        </div>
        """,
        unsafe_allow_html=True,
    )

    with st.form("researcher_login_form", clear_on_submit=False):
        col1, col2 = st.columns(2)
        with col1:
            username = st.text_input("Researcher Username", placeholder="researcher")
        with col2:
            password = st.text_input("Password", type="password", placeholder="Enter password")
        submitted = st.form_submit_button("Sign In as Researcher", type="primary")
        if submitted:
            user = UserRepository().authenticate(username, password)
            if user:
                st.session_state["researcher_user"] = user
                st.success(f"Signed in as {user['username']}.")
                st.rerun()
            else:
                st.error("Invalid researcher username or password.")

    st.caption("Demo note: Default credentials are defined in `.env.example` (`researcher` / `changeme123!`).")
    return False


def render_student_profile_inputs(key_prefix: str = "pred") -> Dict[str, Any]:
    """
    Render a clean 16-feature student habit & context form (excluding percentage)
    and return the selected values, persisting defaults in session_state.
    """
    defaults = st.session_state.get("student_profile", {})

    col1, col2, col3 = st.columns(3)
    with col1:
        course = st.selectbox(
            "Course",
            SURVEY_QUESTIONS[0]["options"],
            index=SURVEY_QUESTIONS[0]["options"].index(defaults.get("course", "MCA")),
            key=f"{key_prefix}_course",
        )
        year_of_study = st.selectbox(
            "Year of study",
            SURVEY_QUESTIONS[1]["options"],
            index=SURVEY_QUESTIONS[1]["options"].index(defaults.get("year_of_study", "1st")),
            key=f"{key_prefix}_year",
        )
        gender = st.selectbox(
            "Gender (optional)",
            SURVEY_QUESTIONS[2]["options"],
            index=SURVEY_QUESTIONS[2]["options"].index(defaults.get("gender", "Prefer not to say")),
            key=f"{key_prefix}_gender",
        )
        living_arrangement = st.selectbox(
            "Living arrangement",
            SURVEY_QUESTIONS[3]["options"],
            index=SURVEY_QUESTIONS[3]["options"].index(defaults.get("living_arrangement", "With family")),
            key=f"{key_prefix}_living",
        )
        travel_time = st.selectbox(
            "Daily travel time",
            SURVEY_QUESTIONS[4]["options"],
            index=SURVEY_QUESTIONS[4]["options"].index(defaults.get("travel_time", "30–60 min")),
            key=f"{key_prefix}_travel",
        )

    with col2:
        attendance = st.selectbox(
            "Average attendance",
            SURVEY_QUESTIONS[5]["options"],
            index=SURVEY_QUESTIONS[5]["options"].index(defaults.get("attendance", "75–90%")),
            key=f"{key_prefix}_attendance",
        )
        study_hours = st.selectbox(
            "Self-study hours per day",
            SURVEY_QUESTIONS[6]["options"],
            index=SURVEY_QUESTIONS[6]["options"].index(defaults.get("study_hours", "2–4")),
            key=f"{key_prefix}_study",
        )
        sleep_hours = st.selectbox(
            "Average sleep per night",
            SURVEY_QUESTIONS[7]["options"],
            index=SURVEY_QUESTIONS[7]["options"].index(defaults.get("sleep_hours", "6–8")),
            key=f"{key_prefix}_sleep",
        )
        mobile_usage = st.selectbox(
            "Mobile / social media time",
            SURVEY_QUESTIONS[8]["options"],
            index=SURVEY_QUESTIONS[8]["options"].index(defaults.get("mobile_usage", "2–4")),
            key=f"{key_prefix}_mobile",
        )
        reliable_internet = st.selectbox(
            "Reliable internet for studies",
            SURVEY_QUESTIONS[11]["options"],
            index=SURVEY_QUESTIONS[11]["options"].index(defaults.get("reliable_internet", "Yes")),
            key=f"{key_prefix}_internet",
        )

    with col3:
        part_time_job = st.selectbox(
            "Part-time job",
            SURVEY_QUESTIONS[9]["options"],
            index=SURVEY_QUESTIONS[9]["options"].index(defaults.get("part_time_job", "No")),
            key=f"{key_prefix}_job",
        )
        coaching_tuition = st.selectbox(
            "Coaching or tuition",
            SURVEY_QUESTIONS[10]["options"],
            index=SURVEY_QUESTIONS[10]["options"].index(defaults.get("coaching_tuition", "No")),
            key=f"{key_prefix}_coaching",
        )
        family_support = st.slider(
            "Family support (1–5)",
            1,
            5,
            int(defaults.get("family_support", 4)),
            key=f"{key_prefix}_family",
        )
        revision_frequency = st.slider(
            "Revision regularity (1–5)",
            1,
            5,
            int(defaults.get("revision_frequency", 3)),
            key=f"{key_prefix}_revision",
        )
        motivation = st.slider(
            "Motivation to study (1–5)",
            1,
            5,
            int(defaults.get("motivation", 4)),
            key=f"{key_prefix}_motivation",
        )
        scholarship = st.selectbox(
            "Scholarship / concession (optional)",
            SURVEY_QUESTIONS[15]["options"],
            index=SURVEY_QUESTIONS[15]["options"].index(defaults.get("scholarship", "Prefer not to say")),
            key=f"{key_prefix}_scholarship",
        )

    profile = {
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
    }
    st.session_state["student_profile"] = profile
    return profile

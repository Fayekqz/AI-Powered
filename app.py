"""Main Streamlit entry point for the Student Success Intelligence System."""

from pathlib import Path
import streamlit as st

from config.settings import APP_NAME, APP_SHORT_NAME, APP_TAGLINE, BASE_DIR
from database.db import init_db
from pages.about import render_about_page
from pages.analytics import render_analytics_page
from pages.explainable_ai import render_explainable_ai_page
from pages.landing import render_landing_page
from pages.my_report import render_my_report_page
from pages.overview import render_overview_page
from pages.prediction import render_prediction_page
from pages.progress import render_progress_page
from pages.reports import render_reports_page
from pages.risk_analysis import render_risk_analysis_page
from pages.simulator import render_simulator_page
from pages.study_planner import render_study_planner_page
from pages.survey import render_survey_page

st.set_page_config(
    page_title=APP_NAME,
    page_icon="🎓",
    layout="wide",
    initial_sidebar_state="expanded",
)


def _load_css() -> None:
    css_path = Path(BASE_DIR) / "assets" / "style.css"
    if css_path.exists():
        st.markdown(f"<style>{css_path.read_text(encoding='utf-8')}</style>", unsafe_allow_html=True)


NAV_ITEMS = [
    ("Overview", "📊", render_overview_page),
    ("Student Analytics", "📈", render_analytics_page),
    ("AI Performance Prediction", "🤖", render_prediction_page),
    ("Performance Risk Analysis", "🛡️", render_risk_analysis_page),
    ("What-if Simulator", "🎛️", render_simulator_page),
    ("Explainable AI", "🔍", render_explainable_ai_page),
    ("Study Planner", "📅", render_study_planner_page),
    ("Student Progress", "📉", render_progress_page),
    ("Reports", "📁", render_reports_page),
    ("Student Survey", "📝", render_survey_page),
    ("My Report", "📄", render_my_report_page),
    ("About Project", "ℹ️", render_about_page),
]


def main() -> None:
    """Initialize DB, render SaaS sidebar navigation, and dispatch active view."""
    init_db()
    _load_css()

    if "current_page" not in st.session_state:
        st.session_state["current_page"] = "Landing"

    with st.sidebar:
        logo_path = Path(BASE_DIR) / "assets" / "logo.png"
        if logo_path.exists():
            col_logo, col_title = st.columns([0.28, 0.72])
            with col_logo:
                st.image(str(logo_path), width=46)
            with col_title:
                st.markdown(
                    f"""
                    <div class="sidebar-brand" style="border:none;margin:0;padding:0;">
                        <div class="sidebar-brand-title">{APP_SHORT_NAME}</div>
                        <div class="sidebar-brand-sub">EdTech Intelligence</div>
                    </div>
                    """,
                    unsafe_allow_html=True,
                )
        else:
            st.markdown(
                f"""
                <div class="sidebar-brand">
                    <div class="sidebar-brand-title">{APP_SHORT_NAME}</div>
                    <div class="sidebar-brand-sub">{APP_TAGLINE}</div>
                </div>
                """,
                unsafe_allow_html=True,
            )

        is_landing = st.session_state["current_page"] == "Landing"
        if st.button(
            "🏠  Home / Landing",
            key="nav_landing",
            type="primary" if is_landing else "secondary",
            use_container_width=True,
        ):
            st.session_state["current_page"] = "Landing"
            st.rerun()

        st.markdown('<div class="sidebar-section-label">Platform Modules</div>', unsafe_allow_html=True)

        for label, icon, _ in NAV_ITEMS:
            is_active = st.session_state["current_page"] == label
            if st.button(
                f"{icon}  {label}",
                key=f"nav_{label}",
                type="primary" if is_active else "secondary",
                use_container_width=True,
            ):
                st.session_state["current_page"] = label
                st.rerun()

        st.markdown('<div class="sidebar-section-label">Session</div>', unsafe_allow_html=True)
        user = st.session_state.get("researcher_user")
        if user:
            st.caption(f"Signed in: **{user['username']}** ({user['role']})")
            if st.button("Sign Out Researcher", key="btn_signout", use_container_width=True):
                st.session_state.pop("researcher_user", None)
                st.rerun()
        else:
            st.caption("Mode: **Public / Student**")

    current = st.session_state["current_page"]
    if current == "Landing":
        render_landing_page()
        return

    page_map = {label: fn for label, _, fn in NAV_ITEMS}
    render_fn = page_map.get(current, render_landing_page)
    render_fn()


if __name__ == "__main__":
    main()

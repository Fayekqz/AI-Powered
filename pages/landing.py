"""Landing Page for Student Success Intelligence System."""

import streamlit as st

from config.settings import APP_NAME, APP_SUBTITLE, APP_TAGLINE


def render_landing_page() -> None:
    """Render the premium EdTech SaaS landing page."""
    st.markdown(
        f"""
        <div class="hero-banner">
            <div class="hero-pill">MCA Academic Research &amp; EdTech Analytics Platform</div>
            <h1 class="hero-title">{APP_NAME}</h1>
            <p class="hero-tagline">{APP_TAGLINE}</p>
            <p class="hero-desc">
                {APP_SUBTITLE}. Analyse how study habits, attendance, sleep, digital screen time,
                commute, and support systems are associated with academic outcomes among Indian
                college students — powered by transparent Machine Learning, Explainable AI, and
                supportive study planning.
            </p>
        </div>
        """,
        unsafe_allow_html=True,
    )

    col_cta1, col_cta2, col_cta3 = st.columns(3)
    with col_cta1:
        if st.button("Take 17-Question Student Survey", type="primary", use_container_width=True):
            st.session_state["current_page"] = "Student Survey"
            st.rerun()
    with col_cta2:
        if st.button("Try AI Predictor & Simulator", type="secondary", use_container_width=True):
            st.session_state["current_page"] = "AI Performance Prediction"
            st.rerun()
    with col_cta3:
        if st.button("Open Researcher Overview", type="secondary", use_container_width=True):
            st.session_state["current_page"] = "Overview"
            st.rerun()

    st.markdown("<br>", unsafe_allow_html=True)

    # Feature Highlights Grid
    st.subheader("Platform Capabilities")
    c1, c2, c3 = st.columns(3)
    with c1:
        st.markdown(
            """
            <div class="saas-card">
                <span class="badge badge-indigo">Student Experience</span>
                <h3 style="margin-top:0.65rem;">Anonymous 17-Question Survey</h3>
                <p style="color:#475569;font-size:0.88rem;">
                    Collects academic, lifestyle, and study-habit responses with zero personal
                    identifiers — no names, emails, phone numbers, or roll numbers.
                </p>
            </div>
            """,
            unsafe_allow_html=True,
        )
        st.markdown(
            """
            <div class="saas-card">
                <span class="badge badge-emerald">Self-Improvement</span>
                <h3 style="margin-top:0.65rem;">What-If Habit Simulator</h3>
                <p style="color:#475569;font-size:0.88rem;">
                    Interactively adjust study hours, attendance, sleep, and mobile usage to see
                    how the trained ML model's estimate responds in real time.
                </p>
            </div>
            """,
            unsafe_allow_html=True,
        )
    with c2:
        st.markdown(
            """
            <div class="saas-card">
                <span class="badge badge-indigo">Researcher Analytics</span>
                <h3 style="margin-top:0.65rem;">Data Cleaning &amp; 12-Chart Dashboard</h3>
                <p style="color:#475569;font-size:0.88rem;">
                    Validates uploaded CSVs, detects duplicates and missing values, separates
                    synthetic demo data, and updates 12 interactive charts dynamically.
                </p>
            </div>
            """,
            unsafe_allow_html=True,
        )
        st.markdown(
            """
            <div class="saas-card">
                <span class="badge badge-amber">Transparency</span>
                <h3 style="margin-top:0.65rem;">Explainable AI (SHAP &amp; Permutation)</h3>
                <p style="color:#475569;font-size:0.88rem;">
                    Reveals which features most influence predictions while clearly distinguishing
                    statistical association from real-world causation.
                </p>
            </div>
            """,
            unsafe_allow_html=True,
        )
    with c3:
        st.markdown(
            """
            <div class="saas-card">
                <span class="badge badge-indigo">Machine Learning</span>
                <h3 style="margin-top:0.65rem;">3-Model Validation Pipeline</h3>
                <p style="color:#475569;font-size:0.88rem;">
                    Compares Linear Regression, Random Forest, and Gradient Boosting on an 80/20
                    split using MAE, RMSE, and R² without fabricated metrics.
                </p>
            </div>
            """,
            unsafe_allow_html=True,
        )
        st.markdown(
            """
            <div class="saas-card">
                <span class="badge badge-emerald">Actionable Output</span>
                <h3 style="margin-top:0.65rem;">Study Planner &amp; PDF Reports</h3>
                <p style="color:#475569;font-size:0.88rem;">
                    Generates personalized weekly schedules, consent-based semester progress
                    tracking, and multi-page ReportLab PDF reports.
                </p>
            </div>
            """,
            unsafe_allow_html=True,
        )

    # Role-based quick navigation
    st.markdown("<br>", unsafe_allow_html=True)
    r1, r2 = st.columns(2)
    with r1:
        st.markdown(
            """
            <div class="saas-card">
                <h3>For Students</h3>
                <p style="color:#475569;font-size:0.88rem;">
                    Submit your anonymous survey, check your AI performance estimate, explore
                    what-if habit changes, build a weekly study plan, and download your personal PDF report.
                </p>
            </div>
            """,
            unsafe_allow_html=True,
        )
        if st.button("Go to Student Study Planner", use_container_width=True):
            st.session_state["current_page"] = "Study Planner"
            st.rerun()
    with r2:
        st.markdown(
            """
            <div class="saas-card">
                <h3>For Researchers &amp; Faculty</h3>
                <p style="color:#475569;font-size:0.88rem;">
                    Upload and clean survey CSVs, inspect data quality, train and compare ML models,
                    explore subgroup support needs, and export aggregate insights.
                </p>
            </div>
            """,
            unsafe_allow_html=True,
        )
        if st.button("Go to Researcher Analytics", use_container_width=True):
            st.session_state["current_page"] = "Student Analytics"
            st.rerun()

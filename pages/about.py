"""About Project Page: MCA Synopsis Overview, Methodology, Ethics & Tech Stack."""

import streamlit as st

from config.settings import APP_NAME, APP_SUBTITLE, APP_TAGLINE
from pages.ui_components import render_page_header


def render_about_page() -> None:
    """Render the About Project documentation page."""
    render_page_header(
        "About Project",
        f"{APP_NAME} — {APP_SUBTITLE}",
        badge_text="MCA Academic Project",
    )

    c1, c2 = st.columns(2)
    with c1:
        st.markdown(
            f"""
            <div class="saas-card">
                <h3>Project Objective</h3>
                <p style="color:#475569;font-size:0.9rem;">
                    <b>{APP_NAME}</b> (<i>{APP_TAGLINE}</i>) is an academic analytics platform
                    designed to study how study hours, attendance, sleep duration, mobile usage,
                    coaching/tuition, family support, motivation, revision habits, travel time,
                    and internet availability are associated with academic performance among Indian
                    college students.
                </p>
            </div>
            """,
            unsafe_allow_html=True,
        )
        st.markdown(
            """
            <div class="saas-card">
                <h3>Ethics, Privacy &amp; Correlation vs Causation</h3>
                <ul style="color:#475569;font-size:0.88rem;padding-left:1.2rem;">
                    <li><b>Anonymous by Design:</b> Never collects names, emails, phone numbers, or roll numbers.</li>
                    <li><b>Correlation != Causation:</b> All dashboard insights and XAI charts explicitly state statistical association rather than causal proof.</li>
                    <li><b>Supportive Language:</b> Risk tiers identify support opportunities without labelling students as failures.</li>
                    <li><b>Data Transparency:</b> Synthetic demo data is clearly tagged and never silently mixed with genuine responses.</li>
                </ul>
            </div>
            """,
            unsafe_allow_html=True,
        )

    with c2:
        st.markdown(
            """
            <div class="saas-card">
                <h3>Technology Stack</h3>
                <ul style="color:#475569;font-size:0.88rem;padding-left:1.2rem;">
                    <li><b>Frontend:</b> Streamlit + Custom EdTech SaaS CSS</li>
                    <li><b>Backend &amp; Data:</b> Python 3.10+, Pandas, NumPy</li>
                    <li><b>Visualisation:</b> Plotly, Matplotlib, Seaborn</li>
                    <li><b>Machine Learning:</b> Scikit-learn (Linear Regression, Random Forest, Gradient Boosting), Joblib</li>
                    <li><b>Explainable AI:</b> SHAP + Permutation Feature Importance fallback</li>
                    <li><b>Database &amp; Reports:</b> SQLite (parameterised queries) + ReportLab PDF</li>
                </ul>
            </div>
            """,
            unsafe_allow_html=True,
        )
        st.markdown(
            """
            <div class="saas-card">
                <h3>12 Integrated Modules</h3>
                <p style="color:#475569;font-size:0.88rem;">
                    Overview &bull; Student Analytics &bull; AI Performance Prediction &bull;
                    Performance Risk Analysis &bull; What-if Simulator &bull; Explainable AI &bull;
                    Study Planner &bull; Student Progress &bull; Reports &bull; Student Survey &bull;
                    My Report &bull; About Project
                </p>
            </div>
            """,
            unsafe_allow_html=True,
        )

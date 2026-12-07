"""Reports Page (Researcher Aggregate Exports & Model Summary)."""

import pandas as pd
import streamlit as st

from database.repositories import ModelMetadataRepository
from modules.analytics import compute_kpis
from pages.ui_components import (
    get_active_dataset,
    render_empty_state,
    render_page_header,
    render_researcher_auth_gate,
)


def render_reports_page() -> None:
    """Render the Researcher Reports & Aggregate Export page."""
    render_page_header(
        "Researcher Reports & Exports",
        "Download cleaned cohort data, aggregate summaries, and ML evaluation tables.",
        badge_text="Researcher Exports",
    )

    if not render_researcher_auth_gate("Researcher Reports"):
        return

    df = get_active_dataset()
    if df.empty:
        render_empty_state(
            "No Cohort Data Available",
            "Load demonstration data or collect survey responses in Overview first.",
        )
        return

    kpis = compute_kpis(df)
    st.subheader("Cohort Executive Summary")
    summary_table = pd.DataFrame(
        [
            {"Metric": "Total Responses", "Value": kpis["total_responses"]},
            {"Metric": "Average Academic Percentage", "Value": f"{kpis['avg_percentage']}%"},
            {"Metric": "Pass Rate (>= 40%)", "Value": f"{kpis['pass_percentage']}%"},
            {"Metric": "Average Daily Study Hours", "Value": f"{kpis['avg_study_hours']} hrs"},
            {"Metric": "Average Attendance", "Value": f"{kpis['avg_attendance']}%"},
            {"Metric": "Students Needing Support (< 55%)", "Value": f"{kpis['needing_support_count']} ({kpis['needing_support_pct']}%)"},
        ]
    )
    st.dataframe(summary_table, use_container_width=True, hide_index=True)

    c1, c2 = st.columns(2)
    with c1:
        st.download_button(
            "Download Anonymous Cohort Dataset (CSV)",
            data=df.to_csv(index=False).encode("utf-8"),
            file_name="cohort_survey_data.csv",
            mime="text/csv",
            type="primary",
        )
    with c2:
        st.download_button(
            "Download Executive Summary (CSV)",
            data=summary_table.to_csv(index=False).encode("utf-8"),
            file_name="cohort_executive_summary.csv",
            mime="text/csv",
        )

    latest_models = ModelMetadataRepository().get_latest_run()
    if latest_models:
        st.subheader("Latest ML Model Evaluation Summary")
        m_df = pd.DataFrame(latest_models)[
            ["model_name", "mae", "rmse", "r2_score", "train_size", "test_size", "data_source_summary", "trained_at"]
        ]
        st.dataframe(m_df, use_container_width=True, hide_index=True)

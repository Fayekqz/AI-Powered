"""Optional Consent-Based Student Progress Tracking Page."""

import plotly.express as px
import streamlit as st

from config.settings import PALETTE, SURVEY_QUESTIONS
from database.repositories import ProgressRepository
from modules.progress_tracking import (
    get_student_progress_summary,
    save_student_progress_snapshot,
)
from pages.ui_components import apply_plotly_theme, render_kpi_card, render_page_header


def render_progress_page() -> None:
    """Render the optional, consent-based semester progress tracker."""
    render_page_header(
        "Student Progress Tracker",
        "Optionally track your academic trend across semesters using an anonymous access code.",
        badge_text="Consent-First Privacy",
    )

    st.info(
        "**Privacy Notice:** Progress tracking is completely optional. If you choose to save a snapshot, "
        "we store only a one-way cryptographic hash of your anonymous access code, semester label, "
        "percentage, study hours, attendance, and revision rating. We never store names, emails, or roll numbers, "
        "and individual records are never shown in researcher dashboards."
    )

    tab_save, tab_view = st.tabs(["Record Semester Snapshot / Self-Check", "View My Semester Trend"])

    with tab_save:
        with st.form("progress_snapshot_form"):
            c1, c2 = st.columns(2)
            with c1:
                semester = st.text_input("Academic Semester", value="Semester 1", placeholder="e.g., Semester 2")
                percentage = st.number_input("Academic Percentage (0–100)", 0.0, 100.0, 72.0, 0.5)
                study_hours = st.selectbox("Self-study hours/day", SURVEY_QUESTIONS[6]["options"], index=2)
            with c2:
                attendance = st.selectbox("Average attendance", ["Below 60%", "60–75%", "75–90%", "Above 90%"], index=2)
                revision_freq = st.slider("Revision regularity (1–5)", 1, 5, 3)
                access_code = st.text_input(
                    "Anonymous Access Code (required only if saving)",
                    type="password",
                    placeholder="Choose a private 4+ character code",
                )

            consent = st.checkbox(
                "I explicitly consent to saving this anonymous semester snapshot under my access code.",
                value=False,
            )

            col_b1, col_b2 = st.columns(2)
            save_clicked = col_b1.form_submit_button("Save Snapshot with Consent", type="primary")
            check_only = col_b2.form_submit_button("Run Self-Check Without Saving")

        if check_only:
            st.success(
                f"**Self-Check Complete (Not Saved):** {semester} — {percentage:.1f}% | "
                f"Study: {study_hours} hrs/day | Attendance: {attendance} | Revision: {revision_freq}/5."
            )

        if save_clicked:
            res = save_student_progress_snapshot(
                access_code=access_code,
                semester=semester,
                percentage=percentage,
                study_hours=study_hours,
                attendance=attendance,
                revision_frequency=revision_freq,
                consent_given=consent,
            )
            if res["success"]:
                st.success("Anonymous semester snapshot saved! Switch to 'View My Semester Trend' to inspect your history.")
            else:
                st.error(res["error"])

    with tab_view:
        lookup_code = st.text_input(
            "Enter Your Anonymous Access Code",
            type="password",
            key="progress_lookup_code",
            placeholder="Enter the same access code you used to save snapshots",
        )
        if lookup_code:
            summary = get_student_progress_summary(lookup_code)
            if not summary["success"]:
                st.error(summary["error"])
            elif not summary["has_records"]:
                st.warning("No saved snapshots found for that access code.")
            else:
                hist_df = summary["history_df"]
                k1, k2, k3 = st.columns(3)
                with k1:
                    render_kpi_card("Latest Semester", summary["latest_semester"], f"{summary['total_snapshots']} snapshot(s)", "indigo")
                with k2:
                    render_kpi_card("Latest Percentage", f"{summary['latest_percentage']:.1f}%", "Most recent entry", "violet")
                with k3:
                    chg = summary["change"]
                    chg_str = f"{'+' if chg >= 0 else ''}{chg:.1f}%" if chg is not None else "N/A"
                    render_kpi_card("Change vs Previous", chg_str, "Semester-over-semester", "emerald" if (chg or 0) >= 0 else "amber")

                fig = px.line(
                    hist_df,
                    x="semester",
                    y="percentage",
                    markers=True,
                    title="Semester-Wise Academic Percentage Trend",
                    color_discrete_sequence=[PALETTE["indigo"]],
                )
                fig.update_yaxes(range=[0, 100])
                st.plotly_chart(apply_plotly_theme(fig, height=340), use_container_width=True)

                st.dataframe(
                    hist_df[["semester", "percentage", "study_hours", "attendance", "revision_frequency", "created_at"]],
                    use_container_width=True,
                    hide_index=True,
                )

                if st.button("Delete My Saved Progress Records", type="secondary"):
                    deleted = ProgressRepository().delete_history(lookup_code)
                    st.warning(f"Deleted {deleted} saved progress record(s).")
                    st.rerun()

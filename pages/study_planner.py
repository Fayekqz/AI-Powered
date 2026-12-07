"""Personalized Study Planner & Recommendations Page."""

import streamlit as st

from modules.recommendations import generate_recommendations
from modules.study_planner import build_weekly_study_plan, schedule_to_markdown
from pages.ui_components import (
    render_kpi_card,
    render_page_header,
    render_student_profile_inputs,
)


def render_study_planner_page() -> None:
    """Render the personalized study planner and weekly schedule generator."""
    render_page_header(
        "Personalized Study Planner",
        "Actionable study recommendations, daily targets, revision blocks, and downloadable weekly schedule.",
        badge_text="Student Planner",
    )

    with st.expander("Your Current Study Habits & Context", expanded=False):
        profile = render_student_profile_inputs(key_prefix="planner")

    recs = generate_recommendations(profile)
    plan = build_weekly_study_plan(profile)

    c1, c2, c3 = st.columns(3)
    with c1:
        render_kpi_card("Daily Study Target", f"{plan['daily_target_hours']} hrs/day", plan["block_structure"], "indigo")
    with c2:
        render_kpi_card("Break Cadence", "50 / 10 min", "Focused block + short break", "emerald")
    with c3:
        render_kpi_card("Weekly Goals", f"{len(plan['weekly_goals'])} targets", "Actionable milestones", "violet")

    st.markdown("<br>", unsafe_allow_html=True)
    col_rec, col_goals = st.columns([1.2, 1])

    with col_rec:
        st.subheader("Personalized Recommendations")
        for rec in recs:
            badge_cls = "badge-amber" if rec["priority"] == "High" else ("badge-emerald" if rec["priority"] == "Maintain" else "badge-indigo")
            st.markdown(
                f"""
                <div class="saas-card" style="padding:1rem 1.15rem;margin-bottom:0.75rem;">
                    <span class="badge {badge_cls}">{rec['priority']}</span>
                    <strong style="margin-left:0.4rem;">{rec['area']}</strong>
                    <p style="color:#475569;font-size:0.88rem;margin:0.4rem 0 0 0;">{rec['recommendation']}</p>
                </div>
                """,
                unsafe_allow_html=True,
            )

    with col_goals:
        st.subheader("Weekly Goals & Break Schedule")
        st.markdown(
            f"""
            <div class="saas-card">
                <p style="font-size:0.88rem;color:#334155;"><b>Break & Recovery Rule:</b><br>{plan['break_rule']}</p>
                <hr style="border:none;border-top:1px solid #E2E8F0;margin:0.75rem 0;">
                <p style="font-size:0.88rem;font-weight:600;margin-bottom:0.4rem;">Weekly Milestones:</p>
            </div>
            """,
            unsafe_allow_html=True,
        )
        for g in plan["weekly_goals"]:
            st.write(f"- {g}")

    st.subheader("Weekly Study Schedule (Monday–Sunday)")
    st.dataframe(plan["schedule_df"], use_container_width=True, hide_index=True)

    md_text = schedule_to_markdown(plan)
    csv_text = plan["schedule_df"].to_csv(index=False)

    d1, d2 = st.columns(2)
    with d1:
        st.download_button(
            "Download Weekly Plan (Markdown)",
            data=md_text.encode("utf-8"),
            file_name="weekly_study_plan.md",
            mime="text/markdown",
            type="primary",
        )
    with d2:
        st.download_button(
            "Download Weekly Schedule (CSV)",
            data=csv_text.encode("utf-8"),
            file_name="weekly_study_schedule.csv",
            mime="text/csv",
        )

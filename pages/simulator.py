"""Interactive What-If Simulator Page."""

import pandas as pd
import plotly.graph_objects as go
import streamlit as st

from config.settings import PALETTE, SURVEY_QUESTIONS
from modules.simulator import run_what_if_simulation
from pages.ui_components import (
    apply_plotly_theme,
    render_kpi_card,
    render_page_header,
    render_student_profile_inputs,
)


def render_simulator_page() -> None:
    """Render the interactive What-If Habit Simulator."""
    render_page_header(
        "What-If Habit Simulator",
        "Compare your Current Scenario against Modified Study Habits using the trained ML model.",
        badge_text="Interactive Simulator",
    )

    with st.expander("1. Current Student Baseline Profile", expanded=False):
        baseline = render_student_profile_inputs(key_prefix="sim_base")

    st.subheader("2. Adjust Habits for Modified Scenario")
    m1, m2, m3 = st.columns(3)
    with m1:
        mod_study = st.select_slider(
            "Study hours/day",
            options=SURVEY_QUESTIONS[6]["options"],
            value=baseline["study_hours"],
        )
        mod_attendance = st.select_slider(
            "Average attendance",
            options=["Below 60%", "60–75%", "75–90%", "Above 90%"],
            value=baseline["attendance"] if baseline["attendance"] != "Not sure" else "75–90%",
        )
    with m2:
        mod_sleep = st.select_slider(
            "Sleep per night",
            options=SURVEY_QUESTIONS[7]["options"],
            value=baseline["sleep_hours"],
        )
        mod_mobile = st.select_slider(
            "Mobile / social media time",
            options=SURVEY_QUESTIONS[8]["options"],
            value=baseline["mobile_usage"],
        )
    with m3:
        mod_revision = st.slider("Revision regularity (1–5)", 1, 5, int(baseline["revision_frequency"]))
        mod_motivation = st.slider("Motivation (1–5)", 1, 5, int(baseline["motivation"]))
        mod_family = st.slider("Family support (1–5)", 1, 5, int(baseline["family_support"]))

    modified_habits = {
        "study_hours": mod_study,
        "attendance": mod_attendance,
        "sleep_hours": mod_sleep,
        "mobile_usage": mod_mobile,
        "revision_frequency": mod_revision,
        "motivation": mod_motivation,
        "family_support": mod_family,
    }

    sim_res = run_what_if_simulation(baseline, modified_habits)
    if not sim_res.get("success"):
        st.warning(sim_res.get("error", "Train a model in Overview first to use the simulator."))
        return

    st.markdown("<br>", unsafe_allow_html=True)
    k1, k2, k3 = st.columns(3)
    with k1:
        render_kpi_card("Current Scenario", f"{sim_res['original_percentage']:.1f}%", "Original habits estimate", "slate" if False else "indigo")
    with k2:
        render_kpi_card("Modified Scenario", f"{sim_res['modified_percentage']:.1f}%", "Adjusted habits estimate", "violet")
    with k3:
        diff = sim_res["difference"]
        sign = "+" if diff >= 0 else ""
        accent = "emerald" if diff > 0 else ("rose" if diff < 0 else "blue")
        render_kpi_card("Estimated Difference", f"{sign}{diff:.2f}%", f"Model: {sim_res['model_name']}", accent)

    col_chart, col_changes = st.columns([1.2, 1])
    with col_chart:
        fig = go.Figure(
            data=[
                go.Bar(
                    x=["Current Scenario", "Modified Scenario"],
                    y=[sim_res["original_percentage"], sim_res["modified_percentage"]],
                    text=[f"{sim_res['original_percentage']:.1f}%", f"{sim_res['modified_percentage']:.1f}%"],
                    textposition="outside",
                    marker_color=[PALETTE["indigo"], PALETTE["emerald"] if sim_res["difference"] >= 0 else PALETTE["amber"]],
                )
            ]
        )
        fig.update_layout(title="Current vs Modified Scenario Estimate", yaxis_range=[0, 105])
        st.plotly_chart(apply_plotly_theme(fig, height=340), use_container_width=True)

    with col_changes:
        st.markdown("#### Changed Input Values")
        if sim_res["changes"]:
            st.dataframe(pd.DataFrame(sim_res["changes"]), use_container_width=True, hide_index=True)
        else:
            st.info("Move any slider above to compare a modified habit scenario.")

    st.caption(sim_res["disclaimer"])

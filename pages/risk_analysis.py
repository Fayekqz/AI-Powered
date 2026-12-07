"""Performance Risk & Support Analysis Page (Group-Level, Supportive)."""

import plotly.express as px
import streamlit as st

from config.settings import (
    DEFAULT_HIGH_THRESHOLD,
    DEFAULT_MODERATE_THRESHOLD,
    MIN_SUBGROUP_SIZE,
    PALETTE,
)
from modules.risk_analysis import analyze_performance_categories
from pages.ui_components import (
    apply_plotly_theme,
    get_active_dataset,
    render_empty_state,
    render_kpi_card,
    render_page_header,
    render_researcher_auth_gate,
)


def render_risk_analysis_page() -> None:
    """Render the Performance Risk & Support Analysis page."""
    render_page_header(
        "Performance Risk & Support Analysis",
        "Identify groups that may benefit from additional academic mentoring using configurable thresholds.",
        badge_text="Supportive Analytics",
    )

    if not render_researcher_auth_gate("Performance Risk Analysis"):
        return

    df = get_active_dataset()
    if df.empty:
        render_empty_state(
            "No Dataset Available",
            "Load demonstration data or collect survey responses in Overview first.",
        )
        return

    with st.expander("Configure Performance Category Thresholds", expanded=True):
        t1, t2 = st.columns(2)
        high_th = t1.slider("High Performance Potential Threshold (%)", 65.0, 90.0, DEFAULT_HIGH_THRESHOLD, 1.0)
        mod_th = t2.slider("Moderate Performance Potential Threshold (%)", 35.0, high_th - 5.0, DEFAULT_MODERATE_THRESHOLD, 1.0)

    categorized_df, analysis = analyze_performance_categories(
        df,
        high_threshold=high_th,
        moderate_threshold=mod_th,
        min_subgroup_size=MIN_SUBGROUP_SIZE,
    )
    summary_df = analysis["summary_df"]

    c1, c2, c3 = st.columns(3)
    for col_widget, (_, row), accent in zip(
        [c1, c2, c3],
        summary_df.iterrows(),
        ["emerald", "indigo", "amber"],
    ):
        with col_widget:
            render_kpi_card(
                row["Category"],
                f"{row['Students']} students",
                f"{row['Share (%)']}% of total | Avg: {row['Avg Percentage'] or 'N/A'}%",
                accent,
            )

    st.markdown("<br>", unsafe_allow_html=True)
    col_ch1, col_ch2 = st.columns(2)
    with col_ch1:
        fig_dist = px.bar(
            summary_df,
            x="Category",
            y="Students",
            color="Category",
            text="Share (%)",
            title="Student Distribution by Support Category",
            color_discrete_map={
                "High Performance Potential": PALETTE["emerald"],
                "Moderate Performance Potential": PALETTE["indigo"],
                "Needs Improvement": PALETTE["amber"],
            },
        )
        fig_dist.update_traces(texttemplate="%{text}%", textposition="outside")
        fig_dist.update_layout(showlegend=False)
        st.plotly_chart(apply_plotly_theme(fig_dist), use_container_width=True)

    with col_ch2:
        fig_habits = px.bar(
            summary_df.dropna(subset=["Avg Study Hours"]),
            x="Category",
            y=["Avg Study Hours", "Avg Revision (1-5)", "Avg Mobile Hours"],
            barmode="group",
            title="Average Habit Patterns by Category",
            color_discrete_sequence=[PALETTE["indigo"], PALETTE["emerald"], PALETTE["rose"]],
        )
        st.plotly_chart(apply_plotly_theme(fig_habits), use_container_width=True)

    st.subheader("Group-Level Summary Table")
    st.dataframe(summary_df, use_container_width=True, hide_index=True)

    course_bd = analysis["course_breakdown"]
    if not course_bd.empty:
        st.subheader("Subgroup Breakdown by Course (Privacy-Protected)")
        st.dataframe(course_bd, use_container_width=True, hide_index=True)
    st.caption(analysis["suppressed_subgroups_note"])
    st.caption(
        "Note: Categories are supportive planning indicators only. They do not label students as failures "
        "and should not be treated as final academic evaluations."
    )

"""Student Analytics Page: 12 Interactive Charts with Dynamic Filters & Non-Causal Insights."""

import plotly.express as px
import streamlit as st

from config.settings import PALETTE, PASS_THRESHOLD_DEFAULT
from modules.analytics import (
    apply_dashboard_filters,
    compute_correlation_matrix,
    compute_kpis,
    generate_group_insight,
)
from modules.data_processing import engineer_numeric_features
from pages.ui_components import (
    apply_plotly_theme,
    get_active_dataset,
    render_chart_insight,
    render_empty_state,
    render_kpi_card,
    render_page_header,
    render_researcher_auth_gate,
)


def render_analytics_page() -> None:
    """Render the 12-chart interactive researcher analytics dashboard."""
    render_page_header(
        "Student Analytics",
        "Explore academic performance patterns across study habits, lifestyle, and demographics.",
        badge_text="Researcher Analytics",
    )

    if not render_researcher_auth_gate("Student Analytics"):
        return

    df = get_active_dataset()
    if df.empty:
        render_empty_state(
            "No Dataset Available",
            "Go to Overview to load the synthetic demonstration dataset, upload a CSV, or collect survey responses.",
        )
        return

    # Dynamic Sidebar/Top Filters
    with st.expander("Filter Cohort", expanded=True):
        f1, f2, f3, f4 = st.columns(4)
        courses = sorted(df["course"].dropna().unique().tolist())
        years = sorted(df["year_of_study"].dropna().unique().tolist())
        genders = sorted(df["gender"].fillna("Prefer not to say").unique().tolist())
        living = sorted(df["living_arrangement"].dropna().unique().tolist())

        sel_courses = f1.multiselect("Course", courses, default=courses)
        sel_years = f2.multiselect("Year of Study", years, default=years)
        sel_genders = f3.multiselect("Gender", genders, default=genders)
        sel_living = f4.multiselect("Living Arrangement", living, default=living)

    filtered = apply_dashboard_filters(df, sel_courses, sel_years, sel_genders, sel_living)
    if filtered.empty:
        render_empty_state(
            "No Matching Records",
            "Your current filter selection produced 0 records. Adjust or reset the filters above.",
        )
        return

    work = engineer_numeric_features(filtered)
    work["passed"] = work["percentage"] >= PASS_THRESHOLD_DEFAULT

    # Dynamic KPIs
    kpis = compute_kpis(filtered)
    k1, k2, k3, k4, k5, k6 = st.columns(6)
    with k1:
        render_kpi_card("Responses", f"{kpis['total_responses']}", "Filtered", "indigo")
    with k2:
        render_kpi_card("Avg Score", f"{kpis['avg_percentage']}%", "Mean percentage", "violet")
    with k3:
        render_kpi_card("Pass Rate", f"{kpis['pass_percentage']}%", ">= 40%", "emerald")
    with k4:
        render_kpi_card("Study Hrs", f"{kpis['avg_study_hours']} h", "Daily mean", "blue")
    with k5:
        render_kpi_card("Attendance", f"{kpis['avg_attendance']}%", "Mean", "indigo")
    with k6:
        render_kpi_card("Support Group", f"{kpis['needing_support_count']}", f"{kpis['needing_support_pct']}% (<55%)", "amber")

    st.markdown("<br>", unsafe_allow_html=True)

    # Row 1: Charts 1 & 2
    c1, c2 = st.columns(2)
    with c1:
        fig1 = px.histogram(
            work,
            x="percentage",
            nbins=15,
            title="1. Academic Percentage Distribution",
            color_discrete_sequence=[PALETTE["indigo"]],
        )
        st.plotly_chart(apply_plotly_theme(fig1), use_container_width=True)
        render_chart_insight(
            f"Mean percentage is {kpis['avg_percentage']}% with a standard deviation of "
            f"{round(float(work['percentage'].std()), 1)}% across {len(work)} records."
        )

    with c2:
        fig2 = px.box(
            work,
            x="study_hours",
            y="percentage",
            color="study_hours",
            category_orders={"study_hours": ["Under 1", "1–2", "2–4", "Over 4"]},
            title="2. Self-Study Hours vs Academic Percentage",
            color_discrete_sequence=[PALETTE["blue"], PALETTE["indigo"], PALETTE["violet"], PALETTE["purple"]],
        )
        fig2.update_layout(showlegend=False)
        st.plotly_chart(apply_plotly_theme(fig2), use_container_width=True)
        render_chart_insight(generate_group_insight(work, "study_hours", "self-study"))

    # Row 2: Charts 3 & 4
    c3, c4 = st.columns(2)
    with c3:
        att_df = work.dropna(subset=["attendance"])
        fig3 = px.box(
            att_df,
            x="attendance",
            y="percentage",
            color="attendance",
            category_orders={"attendance": ["Below 60%", "60–75%", "75–90%", "Above 90%"]},
            title="3. Attendance vs Academic Percentage",
            color_discrete_sequence=[PALETTE["rose"], PALETTE["amber"], PALETTE["blue"], PALETTE["emerald"]],
        )
        fig3.update_layout(showlegend=False)
        st.plotly_chart(apply_plotly_theme(fig3), use_container_width=True)
        render_chart_insight(generate_group_insight(att_df, "attendance", "attendance"))

    with c4:
        fig4 = px.bar(
            work.groupby("sleep_hours", as_index=False)["percentage"].mean(),
            x="sleep_hours",
            y="percentage",
            category_orders={"sleep_hours": ["Under 5", "5–6", "6–8", "Over 8 hours"]},
            title="4. Sleep Duration vs Average Percentage",
            color="sleep_hours",
            color_discrete_sequence=[PALETTE["amber"], PALETTE["blue"], PALETTE["emerald"], PALETTE["violet"]],
        )
        fig4.update_layout(showlegend=False)
        st.plotly_chart(apply_plotly_theme(fig4), use_container_width=True)
        render_chart_insight(generate_group_insight(work, "sleep_hours", "sleep duration"))

    # Row 3: Charts 5 & 6
    c5, c6 = st.columns(2)
    with c5:
        fig5 = px.box(
            work,
            x="mobile_usage",
            y="percentage",
            category_orders={"mobile_usage": ["Under 2", "2–4", "4–6", "Over 6 hours"]},
            title="5. Mobile / Social Media Usage vs Percentage",
            color="mobile_usage",
            color_discrete_sequence=[PALETTE["emerald"], PALETTE["blue"], PALETTE["amber"], PALETTE["rose"]],
        )
        fig5.update_layout(showlegend=False)
        st.plotly_chart(apply_plotly_theme(fig5), use_container_width=True)
        render_chart_insight(generate_group_insight(work, "mobile_usage", "mobile usage"))

    with c6:
        fig6 = px.bar(
            work.groupby("revision_frequency", as_index=False)["percentage"].mean(),
            x="revision_frequency",
            y="percentage",
            title="6. Revision Regularity (1–5) vs Average Percentage",
            color_discrete_sequence=[PALETTE["violet"]],
        )
        st.plotly_chart(apply_plotly_theme(fig6), use_container_width=True)
        render_chart_insight(generate_group_insight(work, "revision_frequency", "revision scale"))

    # Row 4: Charts 7 & 8
    c7, c8 = st.columns(2)
    with c7:
        fig7 = px.bar(
            work.groupby("motivation", as_index=False)["percentage"].mean(),
            x="motivation",
            y="percentage",
            title="7. Motivation (1–5) vs Average Percentage",
            color_discrete_sequence=[PALETTE["indigo"]],
        )
        st.plotly_chart(apply_plotly_theme(fig7), use_container_width=True)
        render_chart_insight(generate_group_insight(work, "motivation", "motivation scale"))

    with c8:
        pass_grp = (
            work.groupby(["course", "living_arrangement"], as_index=False)["passed"]
            .mean()
            .assign(pass_rate=lambda d: (d["passed"] * 100).round(1))
        )
        fig8 = px.bar(
            pass_grp,
            x="course",
            y="pass_rate",
            color="living_arrangement",
            barmode="group",
            title="8. Pass Rate (%) by Course & Living Arrangement",
            color_discrete_sequence=[PALETTE["indigo"], PALETTE["emerald"], PALETTE["amber"]],
        )
        st.plotly_chart(apply_plotly_theme(fig8), use_container_width=True)
        render_chart_insight("Pass rates vary across courses and living arrangements in this sample (non-causal).")

    # Row 5: Charts 9 & 10
    c9, c10 = st.columns(2)
    with c9:
        corr = compute_correlation_matrix(work)
        fig9 = px.imshow(
            corr,
            text_auto=True,
            aspect="auto",
            color_continuous_scale="RdBu_r",
            zmin=-1,
            zmax=1,
            title="9. Feature Correlation Heatmap",
        )
        st.plotly_chart(apply_plotly_theme(fig9, height=400), use_container_width=True)
        render_chart_insight("Correlation values (-1 to +1) show linear associations, not cause-and-effect.")

    with c10:
        fig10 = px.violin(
            work,
            x="coaching_tuition",
            y="percentage",
            box=True,
            color="coaching_tuition",
            title="10. Academic Performance by Coaching / Tuition",
            color_discrete_sequence=[PALETTE["blue"], PALETTE["slate_400"]],
        )
        fig10.update_layout(showlegend=False)
        st.plotly_chart(apply_plotly_theme(fig10, height=400), use_container_width=True)
        render_chart_insight(generate_group_insight(work, "coaching_tuition", "coaching/tuition"))

    # Row 6: Charts 11 & 12
    c11, c12 = st.columns(2)
    with c11:
        fig11 = px.bar(
            work.groupby("family_support", as_index=False)["percentage"].mean(),
            x="family_support",
            y="percentage",
            title="11. Family Support (1–5) vs Average Percentage",
            color_discrete_sequence=[PALETTE["emerald"]],
        )
        st.plotly_chart(apply_plotly_theme(fig11), use_container_width=True)
        render_chart_insight(generate_group_insight(work, "family_support", "family support"))

    with c12:
        fig12 = px.bar(
            work.groupby("travel_time", as_index=False)["percentage"].mean(),
            x="travel_time",
            y="percentage",
            category_orders={"travel_time": ["Under 30 min", "30–60 min", "1–2 hours", "Over 2 hours"]},
            title="12. Daily Travel Time vs Average Percentage",
            color="travel_time",
            color_discrete_sequence=[PALETTE["emerald"], PALETTE["blue"], PALETTE["amber"], PALETTE["rose"]],
        )
        fig12.update_layout(showlegend=False)
        st.plotly_chart(apply_plotly_theme(fig12), use_container_width=True)
        render_chart_insight(generate_group_insight(work, "travel_time", "travel time"))

"""My Report Page: Student's Personal Multi-Page PDF Performance Report."""

import streamlit as st

from modules.explainability import explain_single_prediction
from modules.prediction import predict_student_percentage
from modules.recommendations import generate_recommendations
from modules.report_generator import generate_student_pdf_report
from modules.risk_analysis import categorize_performance
from modules.study_planner import build_weekly_study_plan
from pages.ui_components import (
    render_kpi_card,
    render_page_header,
    render_student_profile_inputs,
)


def render_my_report_page() -> None:
    """Render the Student's Personal PDF Report builder and download page."""
    render_page_header(
        "My Report (Downloadable PDF)",
        "Generate a polished multi-page PDF report with your AI estimate, key factors, and weekly study plan.",
        badge_text="PDF Export",
    )

    with st.expander("Review or Update Your Academic & Habit Inputs", expanded=False):
        profile = render_student_profile_inputs(key_prefix="my_rep")

    pred_res = predict_student_percentage(profile)
    est_pct = pred_res["estimated_percentage"] if pred_res.get("success") else None
    category = categorize_performance(est_pct) if est_pct is not None else "Pending Model Training"

    xai_res = explain_single_prediction(profile)
    factors = xai_res.get("top_features", []) if xai_res.get("success") else []
    recs = generate_recommendations(profile)
    plan = build_weekly_study_plan(profile)

    c1, c2, c3 = st.columns(3)
    with c1:
        render_kpi_card(
            "Estimated Percentage",
            f"{est_pct:.1f}%" if est_pct is not None else "N/A",
            "From trained ML model" if est_pct is not None else "Train model in Overview",
            "indigo",
        )
    with c2:
        render_kpi_card("Support Category", category.replace(" Performance Potential", ""), "Supportive tier", "violet")
    with c3:
        render_kpi_card("Recommendations", f"{len(recs)} items", f"{plan['daily_target_hours']} hrs/day plan", "emerald")

    st.markdown("<br>", unsafe_allow_html=True)
    pdf_bytes = generate_student_pdf_report(
        student_input=profile,
        estimated_percentage=est_pct,
        performance_category=category,
        influencing_factors=factors,
        recommendations=recs,
        weekly_plan=plan,
        model_info=pred_res if pred_res.get("success") else None,
    )

    st.download_button(
        label="Download My Performance Report (PDF)",
        data=pdf_bytes,
        file_name="student_success_report.pdf",
        mime="application/pdf",
        type="primary",
    )
    st.caption(
        "Your PDF report includes your anonymous report ID, academic inputs, model estimate, "
        "performance tier, influencing factors, personalized recommendations, weekly schedule, "
        "and model limitations disclaimer."
    )

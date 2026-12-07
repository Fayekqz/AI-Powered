"""AI Performance Prediction Page."""

import streamlit as st

from modules.explainability import explain_single_prediction
from modules.prediction import predict_student_percentage
from modules.risk_analysis import categorize_performance
from pages.ui_components import (
    render_kpi_card,
    render_page_header,
    render_student_profile_inputs,
)


def render_prediction_page() -> None:
    """Render the AI Performance Prediction page."""
    render_page_header(
        "AI Performance Prediction",
        "Estimate academic percentage from student habits using the best validated ML model.",
        badge_text="ML Estimator",
    )

    with st.expander("Enter or Adjust Student Habits & Context", expanded=True):
        profile = render_student_profile_inputs(key_prefix="ai_pred")

    if st.button("Predict Estimated Academic Percentage", type="primary"):
        res = predict_student_percentage(profile)
        if not res["success"]:
            st.error(res["error"])
            return

        st.session_state["last_prediction"] = res

    res = st.session_state.get("last_prediction") or predict_student_percentage(profile)
    if not res.get("success"):
        st.warning(res.get("error", "Train a model in Overview first to enable predictions."))
        return

    est = res["estimated_percentage"]
    cat = categorize_performance(est)
    accent = "emerald" if cat == "High Performance Potential" else ("indigo" if cat == "Moderate Performance Potential" else "amber")

    st.markdown("<br>", unsafe_allow_html=True)
    c1, c2, c3, c4 = st.columns(4)
    with c1:
        render_kpi_card("Estimated Percentage", f"{est:.1f}%", "Model estimate (not actual marks)", accent)
    with c2:
        render_kpi_card("Support Category", cat.replace(" Performance Potential", ""), "Supportive tier", accent)
    with c3:
        render_kpi_card("Active ML Model", res["model_name"].replace(" Regressor", ""), f"MAE: {res.get('mae')}", "indigo")
    with c4:
        render_kpi_card("Validation R²", f"{res.get('r2_score')}", f"Source: {res.get('data_source_summary')}", "blue")

    for w in res.get("warnings", []):
        st.warning(w)

    exp = explain_single_prediction(profile)
    if exp.get("success") and exp.get("observations"):
        st.markdown("<br>", unsafe_allow_html=True)
        st.subheader("Why the Model Produced This Estimate")
        for obs in exp["observations"]:
            st.write(f"- {obs}")
        st.caption(exp["disclaimer"])

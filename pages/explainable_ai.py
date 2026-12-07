"""Explainable AI (XAI) Page: SHAP / Permutation Importance & Plain-Language Explanations."""

import plotly.express as px
import streamlit as st

from config.settings import PALETTE
from modules.explainability import compute_global_explainability, explain_single_prediction
from pages.ui_components import (
    apply_plotly_theme,
    render_page_header,
    render_student_profile_inputs,
)


def render_explainable_ai_page() -> None:
    """Render the Explainable AI page."""
    render_page_header(
        "Explainable AI (XAI)",
        "Understand which academic and lifestyle features most influence the ML model's estimates.",
        badge_text="Model Transparency",
    )

    xai_res = compute_global_explainability()
    if not xai_res.get("success"):
        st.warning(xai_res.get("error", "Train a model in Overview first to inspect feature importance."))
        return

    st.success(f"**Explainability Method:** {xai_res['method']} | **Active Model:** {xai_res['model_name']}")

    imp_df = xai_res["importance_df"]
    col_chart, col_table = st.columns([1.3, 1])

    with col_chart:
        fig = px.bar(
            imp_df.head(10).sort_values("Importance", ascending=True),
            x="Importance",
            y="Feature",
            orientation="h",
            color="Direction",
            title="Top 10 Most Influential Model Features",
            color_discrete_map={
                "Positive association": PALETTE["emerald"],
                "Negative association": PALETTE["rose"],
                "Context / Non-linear": PALETTE["indigo"],
            },
        )
        st.plotly_chart(apply_plotly_theme(fig, height=420), use_container_width=True)

    with col_table:
        st.markdown("#### Feature Importance & Associations")
        st.dataframe(imp_df, use_container_width=True, hide_index=True)

    st.info(xai_res["disclaimer"])

    st.divider()
    st.subheader("Individual Prediction Explanation")
    with st.expander("Adjust Student Profile to Inspect Local Explanation", expanded=False):
        profile = render_student_profile_inputs(key_prefix="xai_local")

    local_exp = explain_single_prediction(profile)
    if local_exp.get("success"):
        if local_exp.get("observations"):
            for obs in local_exp["observations"]:
                st.write(f"- {obs}")
        else:
            st.write("All input habits are in moderate/balanced ranges according to the model.")

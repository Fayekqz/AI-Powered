"""Overview Page: Executive KPIs, Dataset & CSV Quality Lab, and ML Training Pipeline."""

import plotly.express as px
import pandas as pd
import streamlit as st

from config.settings import PALETTE, PASS_THRESHOLD_DEFAULT
from database.repositories import ModelMetadataRepository, SurveyRepository
from modules.analytics import compute_kpis
from modules.data_processing import clean_and_validate_dataset, generate_synthetic_demo_dataset
from modules.modeling import train_and_evaluate_models
from pages.ui_components import (
    apply_plotly_theme,
    get_active_dataset,
    is_researcher_authenticated,
    render_empty_state,
    render_kpi_card,
    render_page_header,
    render_researcher_auth_gate,
)


def render_overview_page() -> None:
    """Render the Overview dashboard, dataset management, and ML training lab."""
    render_page_header(
        "Overview & Model Lab",
        "High-level academic metrics, dataset quality control, and ML model training.",
        badge_text="Core Hub",
    )

    repo = SurveyRepository()
    source_counts = repo.get_source_counts()
    genuine_cnt = source_counts.get("survey", 0) + source_counts.get("csv_upload", 0)
    synthetic_cnt = source_counts.get("synthetic_demo", 0)

    # Data source transparency bar
    st.info(
        f"**Database Record Breakdown:** Genuine Survey = **{source_counts.get('survey', 0)}** | "
        f"Uploaded CSV = **{source_counts.get('csv_upload', 0)}** | "
        f"Synthetic Demo (clearly labelled) = **{synthetic_cnt}**"
    )

    include_syn = st.checkbox(
        "Include clearly-labelled synthetic demonstration data in analytics & training",
        value=st.session_state.get("include_synthetic_demo", True),
        help="Uncheck to analyse and train exclusively on genuine survey/CSV responses.",
    )
    st.session_state["include_synthetic_demo"] = include_syn

    df = get_active_dataset()

    if df.empty:
        render_empty_state(
            "No Student Records Loaded Yet",
            "Submit responses via the Anonymous Student Survey, or sign in as a Researcher below "
            "to upload a CSV dataset or load the clearly-labelled synthetic demonstration dataset.",
        )
    else:
        kpis = compute_kpis(df, pass_threshold=PASS_THRESHOLD_DEFAULT)
        c1, c2, c3, c4, c5, c6 = st.columns(6)
        with c1:
            render_kpi_card("Responses", f"{kpis['total_responses']}", "Filtered cohort", "indigo")
        with c2:
            render_kpi_card("Avg Percentage", f"{kpis['avg_percentage']}%", "Mean score", "violet")
        with c3:
            render_kpi_card("Pass Rate", f"{kpis['pass_percentage']}%", f">= {int(PASS_THRESHOLD_DEFAULT)}% mark", "emerald")
        with c4:
            render_kpi_card("Avg Study Hrs", f"{kpis['avg_study_hours']} h", "Daily self-study", "blue")
        with c5:
            render_kpi_card("Avg Attendance", f"{kpis['avg_attendance']}%", "Reported mean", "indigo")
        with c6:
            render_kpi_card(
                "Needs Support",
                f"{kpis['needing_support_count']}",
                f"{kpis['needing_support_pct']}% (<55%)",
                "amber",
            )

    st.markdown("<br>", unsafe_allow_html=True)

    # Researcher Dataset & ML Lab
    tab_data, tab_ml = st.tabs(["Dataset Management & Cleaning", "ML Model Training & Comparison"])

    with tab_data:
        if not is_researcher_authenticated():
            render_researcher_auth_gate("Dataset Management & CSV Cleaning")
        else:
            st.subheader("1. Demonstration Dataset (Synthetic)")
            col_d1, col_d2 = st.columns([2, 1])
            with col_d1:
                st.caption(
                    "Load a synthetic 120-record Indian college dataset for testing and demonstration. "
                    "It is tagged `synthetic_demo` and never mixed silently with genuine responses."
                )
            with col_d2:
                b1, b2 = st.columns(2)
                with b1:
                    if st.button("Load Demo Data", type="primary", use_container_width=True):
                        demo_df = generate_synthetic_demo_dataset(n_samples=120, seed=42)
                        cleaned_demo, _, _ = clean_and_validate_dataset(demo_df)
                        inserted = repo.bulk_insert(cleaned_demo, data_source="synthetic_demo")
                        st.success(f"Loaded {inserted} synthetic demonstration records.")
                        st.rerun()
                with b2:
                    if synthetic_cnt > 0 and st.button("Clear Demo Data", use_container_width=True):
                        removed = repo.delete_by_source("synthetic_demo")
                        st.warning(f"Removed {removed} synthetic demo records.")
                        st.rerun()

            st.divider()
            st.subheader("2. Upload & Clean Survey CSV")
            st.caption(
                "Upload a CSV containing the 17 survey columns. Original uploaded data is never "
                "silently altered; invalid rows and duplicates are separated and reported."
            )

            uploaded = st.file_uploader("Upload CSV File", type=["csv"])
            if uploaded is not None:
                try:
                    raw_df = pd.read_csv(uploaded)
                    cleaned_df, invalid_df, summary = clean_and_validate_dataset(raw_df)

                    m1, m2, m3, m4, m5, m6 = st.columns(6)
                    m1.metric("Total Records", summary["total_records"])
                    m2.metric("Total Columns", summary["total_columns"])
                    m3.metric("Missing Values", summary["missing_values"])
                    m4.metric("Duplicate Rows", summary["duplicate_rows"])
                    m5.metric("Valid Records", summary["valid_records"])
                    m6.metric("Invalid Records", summary["invalid_records"])

                    if not summary["column_validation_ok"]:
                        st.error(summary["validation_errors"][0])
                    else:
                        if summary["validation_errors"]:
                            with st.expander("View Validation Issues"):
                                for err in summary["validation_errors"]:
                                    st.write(f"- {err}")

                        if not cleaned_df.empty:
                            st.write("**Cleaned Dataset Preview (First 20 rows)**")
                            st.dataframe(cleaned_df.head(20), use_container_width=True)

                            col_save, col_dl = st.columns(2)
                            with col_save:
                                if st.button("Save Cleaned Records to Database", type="primary"):
                                    count = repo.bulk_insert(cleaned_df, data_source="csv_upload")
                                    st.success(f"Saved {count} validated records as `csv_upload`.")
                                    st.rerun()
                            with col_dl:
                                csv_bytes = cleaned_df.to_csv(index=False).encode("utf-8")
                                st.download_button(
                                    "Download Cleaned CSV",
                                    data=csv_bytes,
                                    file_name="cleaned_student_survey.csv",
                                    mime="text/csv",
                                )
                except Exception as exc:
                    st.error(f"Failed to process uploaded CSV: {exc}")

    with tab_ml:
        st.subheader("Train & Compare Regression Models (80/20 Split)")
        if not is_researcher_authenticated():
            render_researcher_auth_gate("ML Model Training")
        else:
            if df.empty:
                st.warning("Load a dataset first before training models.")
            else:
                source_label = (
                    f"genuine ({genuine_cnt}) + synthetic_demo ({synthetic_cnt})"
                    if include_syn and synthetic_cnt > 0
                    else f"genuine_only ({genuine_cnt})"
                )
                st.write(f"**Active Training Source:** `{source_label}` ({len(df)} records)")
                if st.button("Train & Evaluate All 3 Models", type="primary"):
                    with st.spinner("Training Linear Regression, Random Forest, and Gradient Boosting..."):
                        train_res = train_and_evaluate_models(df, data_source_summary=source_label)
                    if not train_res["success"]:
                        st.error(train_res["error"])
                    else:
                        st.success(
                            f"Training complete! Selected Best Model: **{train_res['selected_model']}** "
                            f"(Train: {train_res['train_size']}, Test: {train_res['test_size']})."
                        )
                        for w in train_res.get("warnings", []):
                            st.warning(w)

        latest_runs = ModelMetadataRepository().get_latest_run()
        if latest_runs:
            st.markdown("#### Latest Model Comparison Results")
            res_df = pd.DataFrame(latest_runs)[
                ["model_name", "mae", "rmse", "r2_score", "train_size", "test_size", "is_selected", "data_source_summary"]
            ]
            res_df["Selected"] = res_df["is_selected"].map({1: "Selected (Lowest MAE)", 0: ""})
            st.dataframe(
                res_df[["model_name", "mae", "rmse", "r2_score", "train_size", "test_size", "Selected", "data_source_summary"]],
                use_container_width=True,
                hide_index=True,
            )

            fig = px.bar(
                res_df,
                x="model_name",
                y="mae",
                color="model_name",
                text="mae",
                title="Validation MAE Comparison (Lower is Better)",
                color_discrete_sequence=[PALETTE["indigo"], PALETTE["violet"], PALETTE["blue"]],
            )
            fig.update_traces(texttemplate="%{text:.2f}", textposition="outside")
            st.plotly_chart(apply_plotly_theme(fig, height=340), use_container_width=True)
        else:
            st.info("No models have been trained yet. Sign in as Researcher and click Train above.")

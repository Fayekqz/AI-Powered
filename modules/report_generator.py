"""Module 10: Multi-page Professional PDF Report Generator using ReportLab."""

from datetime import datetime
from io import BytesIO
from typing import Any, Dict, List, Optional
import uuid

from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.units import mm
from reportlab.platypus import (
    PageBreak,
    Paragraph,
    SimpleDocTemplate,
    Spacer,
    Table,
    TableStyle,
)

from config.settings import APP_NAME, APP_TAGLINE


def generate_student_pdf_report(
    student_input: Dict[str, Any],
    estimated_percentage: Optional[float],
    performance_category: str,
    influencing_factors: List[Dict[str, Any]],
    recommendations: List[Dict[str, str]],
    weekly_plan: Dict[str, Any],
    model_info: Optional[Dict[str, Any]] = None,
    report_id: Optional[str] = None,
) -> bytes:
    """
    Generate a polished multi-page PDF performance report and return raw PDF bytes.
    Handles missing optional values gracefully.
    """
    buffer = BytesIO()
    doc = SimpleDocTemplate(
        buffer,
        pagesize=A4,
        rightMargin=18 * mm,
        leftMargin=18 * mm,
        topMargin=18 * mm,
        bottomMargin=18 * mm,
        title=f"{APP_NAME} - Student Performance Report",
    )

    styles = getSampleStyleSheet()
    navy = colors.HexColor("#0F172A")
    indigo = colors.HexColor("#4F46E5")
    slate = colors.HexColor("#475569")
    light_bg = colors.HexColor("#F8FAFC")
    border_col = colors.HexColor("#CBD5E1")

    title_style = ParagraphStyle(
        "ReportTitle",
        parent=styles["Heading1"],
        fontSize=19,
        textColor=navy,
        spaceAfter=4,
    )
    subtitle_style = ParagraphStyle(
        "ReportSubtitle",
        parent=styles["Normal"],
        fontSize=10,
        textColor=indigo,
        spaceAfter=10,
    )
    h2_style = ParagraphStyle(
        "SectionH2",
        parent=styles["Heading2"],
        fontSize=13,
        textColor=navy,
        spaceBefore=12,
        spaceAfter=6,
    )
    body_style = ParagraphStyle(
        "BodyTextCustom",
        parent=styles["Normal"],
        fontSize=9.5,
        textColor=colors.HexColor("#1E293B"),
        leading=13.5,
    )
    small_style = ParagraphStyle(
        "SmallNote",
        parent=styles["Normal"],
        fontSize=8.5,
        textColor=slate,
        leading=12,
    )

    rep_id = report_id or f"SSIS-{uuid.uuid4().hex[:8].upper()}"
    generated_at = datetime.now().strftime("%Y-%m-%d %H:%M")

    story: List[Any] = []

    # --- PAGE 1: Branding, Summary, Inputs & Influencing Factors ---
    story.append(Paragraph(APP_NAME, title_style))
    story.append(Paragraph(APP_TAGLINE, subtitle_style))

    meta_table = Table(
        [
            ["Anonymous Report ID:", rep_id, "Generated:", generated_at],
            [
                "Estimated Percentage:",
                f"{estimated_percentage:.1f}%" if estimated_percentage is not None else "Not available (model untrained)",
                "Performance Category:",
                performance_category,
            ],
        ],
        colWidths=[38 * mm, 48 * mm, 38 * mm, 50 * mm],
    )
    meta_table.setStyle(
        TableStyle(
            [
                ("BACKGROUND", (0, 0), (-1, -1), light_bg),
                ("BOX", (0, 0), (-1, -1), 0.75, border_col),
                ("INNERGRID", (0, 0), (-1, -1), 0.5, border_col),
                ("FONTNAME", (0, 0), (0, -1), "Helvetica-Bold"),
                ("FONTNAME", (2, 0), (2, -1), "Helvetica-Bold"),
                ("FONTSIZE", (0, 0), (-1, -1), 9),
                ("TEXTCOLOR", (0, 0), (-1, -1), navy),
                ("PADDING", (0, 0), (-1, -1), 6),
            ]
        )
    )
    story.append(meta_table)
    story.append(Spacer(1, 10))

    story.append(Paragraph("1. Student Academic & Lifestyle Inputs", h2_style))
    input_rows = [
        ["Course", str(student_input.get("course", "N/A")), "Year of Study", str(student_input.get("year_of_study", "N/A"))],
        ["Gender (Optional)", str(student_input.get("gender") or "Prefer not to say"), "Living Arrangement", str(student_input.get("living_arrangement", "N/A"))],
        ["Daily Travel Time", str(student_input.get("travel_time", "N/A")), "Average Attendance", str(student_input.get("attendance") or "Not sure")],
        ["Self-Study Hours/Day", str(student_input.get("study_hours", "N/A")), "Sleep Duration/Night", str(student_input.get("sleep_hours", "N/A"))],
        ["Mobile / Social Media", str(student_input.get("mobile_usage", "N/A")), "Part-Time Job", str(student_input.get("part_time_job", "N/A"))],
        ["Coaching / Tuition", str(student_input.get("coaching_tuition", "N/A")), "Reliable Internet", str(student_input.get("reliable_internet", "N/A"))],
        ["Family Support (1-5)", str(student_input.get("family_support", "N/A")), "Revision Regularity (1-5)", str(student_input.get("revision_frequency", "N/A"))],
        ["Motivation (1-5)", str(student_input.get("motivation", "N/A")), "Scholarship (Optional)", str(student_input.get("scholarship") or "Prefer not to say")],
    ]
    input_table = Table(input_rows, colWidths=[40 * mm, 47 * mm, 42 * mm, 45 * mm])
    input_table.setStyle(
        TableStyle(
            [
                ("BOX", (0, 0), (-1, -1), 0.75, border_col),
                ("INNERGRID", (0, 0), (-1, -1), 0.4, border_col),
                ("FONTNAME", (0, 0), (0, -1), "Helvetica-Bold"),
                ("FONTNAME", (2, 0), (2, -1), "Helvetica-Bold"),
                ("FONTSIZE", (0, 0), (-1, -1), 8.5),
                ("BACKGROUND", (0, 0), (0, -1), light_bg),
                ("BACKGROUND", (2, 0), (2, -1), light_bg),
                ("PADDING", (0, 0), (-1, -1), 5),
            ]
        )
    )
    story.append(input_table)
    story.append(Spacer(1, 10))

    story.append(Paragraph("2. Key Model Influencing Factors", h2_style))
    if influencing_factors:
        factor_rows = [["Feature", "Importance Score", "Model Association"]]
        for item in influencing_factors[:6]:
            factor_rows.append(
                [
                    str(item.get("Feature", "")),
                    str(item.get("Importance", "")),
                    str(item.get("Direction", "")),
                ]
            )
        factor_table = Table(factor_rows, colWidths=[64 * mm, 40 * mm, 70 * mm])
        factor_table.setStyle(
            TableStyle(
                [
                    ("BACKGROUND", (0, 0), (-1, 0), navy),
                    ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
                    ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
                    ("FONTSIZE", (0, 0), (-1, -1), 8.5),
                    ("BOX", (0, 0), (-1, -1), 0.75, border_col),
                    ("INNERGRID", (0, 0), (-1, -1), 0.4, border_col),
                    ("PADDING", (0, 0), (-1, -1), 5),
                ]
            )
        )
        story.append(factor_table)
    else:
        story.append(Paragraph("Model explainability factors are unavailable until a model is trained.", body_style))

    # --- PAGE 2: Recommendations, Weekly Plan, Limitations & Disclaimer ---
    story.append(PageBreak())
    story.append(Paragraph("3. Personalized Study Recommendations", h2_style))
    for rec in recommendations:
        story.append(
            Paragraph(
                f"<b>[{rec['priority']}] {rec['area']}:</b> {rec['recommendation']}",
                body_style,
            )
        )
        story.append(Spacer(1, 4))

    story.append(Spacer(1, 6))
    story.append(Paragraph("4. Personalized Weekly Study Schedule", h2_style))
    story.append(
        Paragraph(
            f"Daily Target: <b>{weekly_plan.get('daily_target_hours', 2.5)} hrs/day</b> "
            f"({weekly_plan.get('block_structure', '')}) | {weekly_plan.get('break_rule', '')}",
            small_style,
        )
    )
    story.append(Spacer(1, 5))

    sched_df = weekly_plan.get("schedule_df")
    if sched_df is not None and not sched_df.empty:
        sched_rows = [["Day", "Core Study Block", "Revision Slot", "Focus Goal"]]
        for _, r in sched_df.iterrows():
            sched_rows.append(
                [
                    Paragraph(str(r["Day"]), small_style),
                    Paragraph(str(r["Core Study Block"]), small_style),
                    Paragraph(str(r["Revision Slot"]), small_style),
                    Paragraph(str(r["Focus Goal"]), small_style),
                ]
            )
        sched_table = Table(sched_rows, colWidths=[24 * mm, 50 * mm, 46 * mm, 54 * mm])
        sched_table.setStyle(
            TableStyle(
                [
                    ("BACKGROUND", (0, 0), (-1, 0), indigo),
                    ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
                    ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
                    ("FONTSIZE", (0, 0), (-1, -1), 8),
                    ("VALIGN", (0, 0), (-1, -1), "TOP"),
                    ("BOX", (0, 0), (-1, -1), 0.75, border_col),
                    ("INNERGRID", (0, 0), (-1, -1), 0.4, border_col),
                    ("PADDING", (0, 0), (-1, -1), 5),
                ]
            )
        )
        story.append(sched_table)

    story.append(Spacer(1, 12))
    story.append(Paragraph("5. Model Evaluation Limitations & Academic Disclaimer", h2_style))
    if model_info and model_info.get("model_name"):
        story.append(
            Paragraph(
                f"Active Model: <b>{model_info.get('model_name')}</b> | "
                f"Validation MAE: {model_info.get('mae', 'N/A')} | "
                f"R² Score: {model_info.get('r2_score', 'N/A')} | "
                f"Data Source: {model_info.get('data_source_summary', 'N/A')}.",
                small_style,
            )
        )
        story.append(Spacer(1, 4))

    story.append(
        Paragraph(
            "<b>Important Disclaimer:</b> Estimates produced by this system are statistical "
            "approximations derived from survey patterns and machine learning models. They do not "
            "represent actual exam marks, guaranteed outcomes, or causal relationships. Correlation "
            "between study habits and academic percentages does not imply causation. Use this report "
            "as a supportive planning aid alongside guidance from faculty mentors.",
            small_style,
        )
    )

    doc.build(story)
    return buffer.getvalue()

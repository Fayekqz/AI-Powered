# Student Success Intelligence System

**Understand Performance. Predict Potential. Improve Success.**

An MCA academic project based on the synopsis *"Student Performance Analysis Dashboard for Students"*, built as a production-quality EdTech SaaS analytics platform using Streamlit, Scikit-learn, SHAP, SQLite, Plotly, and ReportLab.

---

## Features Implemented

1. **Landing Page & SaaS Navigation**: Deep-navy sidebar with 12 integrated modules and role-based Student/Researcher flows.
2. **Anonymous 17-Question Student Survey**: Multi-section questionnaire with progress indicator, strict validation, and zero personal identifiers (no names, emails, phone numbers, or roll numbers).
3. **Data Cleaning & Preparation Lab**: CSV upload, column validation, missing-value & duplicate detection, `"Not sure"` handling as `NaN`, numerical range encoding, quality summary, and clear separation of synthetic demo data.
4. **Machine Learning Pipeline**: 80/20 train/test split comparing **Linear Regression**, **Random Forest Regressor**, and **Gradient Boosting Regressor** using MAE, RMSE, and R², automatically selecting the lowest-MAE model and persisting with Joblib.
5. **Overview & 12-Chart Student Analytics**: Dynamic filters (Course, Year, Gender, Living Arrangement), live KPIs, and 12 interactive Plotly charts with non-causal plain-language insights.
6. **Performance Risk & Support Analysis**: Configurable thresholds (`High Performance Potential`, `Moderate Performance Potential`, `Needs Improvement`) with supportive language and minimum subgroup size privacy protection.
7. **Interactive What-If Simulator**: Real-time comparison between Current Scenario and Modified Scenario using the same trained ML model.
8. **Explainable AI (XAI)**: SHAP explainability (with Permutation Feature Importance fallback) and plain-language local explanations.
9. **Personalized Study Planner**: Conditional study recommendations, daily targets, 50/10 break cadence, weekly goals, and downloadable Markdown/CSV schedule.
10. **Consent-Based Student Progress Tracking**: Optional semester snapshots stored under a SHA-256 hashed anonymous access code, plus a no-save self-check mode.
11. **Multi-Page PDF Reports**: ReportLab PDF export with anonymous report ID, inputs, estimate, support tier, key factors, recommendations, weekly schedule, and limitations disclaimer.
12. **Researcher Authentication & SQLite Security**: Parameterised SQL queries and PBKDF2-HMAC-SHA256 password hashing.

---

## Local Setup & Running Instructions

### macOS / Linux

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
streamlit run app.py
```

### Windows (One-Click Setup & Run)

1. **First time on a new Windows computer:** Double-click `setup_windows.bat` (or run it in Command Prompt). It verifies Python, creates `.venv`, installs all packages from `requirements.txt`, creates `.env`, and initializes the SQLite database.
2. **To start the app anytime:** Double-click `start.bat`.

Or manually in PowerShell:

```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
pip install -r requirements.txt
copy .env.example .env
streamlit run app.py
```

### Default Researcher Credentials (Demo)
Configured in `.env.example` (override in `.env` for production):
- **Username:** `researcher`
- **Password:** `changeme123!`

---

## Running Automated Tests

```bash
.venv/bin/pytest -v
```

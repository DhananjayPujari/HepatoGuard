import streamlit as st
from pathlib import Path
import base64

# ==================================================
# HOME PAGE STYLING
# ==================================================

st.html("""
<style>

    /* Reduce empty space around main content */
    [data-testid="stMainBlockContainer"],
    .block-container {
        padding-top: 3.8rem !important;
        padding-bottom: 1rem !important;
        padding-left: 2.5rem !important;
        padding-right: 2.5rem !important;
    }

    /* Compact vertical spacing */
    [data-testid="stMainBlockContainer"]
    [data-testid="stVerticalBlock"] {
        gap: 0.6rem;
    }

    /* Hero section */
    .st-key-hg_hero {
        background: #FFFFFF;
        border-radius: 16px;
        padding: 14px;
    }

    .hero-title {
        font-size: clamp(28px, 2.2vw, 38px);
        font-weight: 750;
        color: #172554;
        line-height: 1.18;
        letter-spacing: -1px;
        margin-bottom: 12px;
    }

    .hero-highlight {
        color: #2563EB;
    }

    .hero-description {
        font-size: 15px;
        color: #475569;
        line-height: 1.6;
        margin-bottom: 12px;
    }

    /* Hero image container */
    .hero-image-container {
        width: 100%;
        display: flex;
        justify-content: center;
        align-items: center;
    }

    /* Hero image styling */
    .hero-image-container img {
        width: auto;
        max-width: 100%;
        height: clamp(160px, 26vh, 240px);
        object-fit: contain;
        border-radius: 12px;
    }

    /* Section headings */
    .section-title {
        font-size: 21px;
        font-weight: 700;
        color: #172554;
        margin: 8px 0;
    }

    /* KPI grid */
    .kpi-grid {
        display: grid;
        grid-template-columns: repeat(4, minmax(0, 1fr));
        gap: 14px;
    }

    .kpi-card {
        background: #FFFFFF;
        border: 1px solid #DBE5F5;
        border-top: 3px solid #2563EB;
        border-radius: 12px;
        padding: 14px 18px;
        box-shadow: 0 3px 10px rgba(23,37,84,0.04);
    }

    .kpi-value {
        font-size: 28px;
        font-weight: 750;
        color: #2563EB;
        line-height: 1.2;
        font-variant-numeric: tabular-nums;
    }

    .kpi-label {
        font-size: 14px;
        font-weight: 600;
        color: #172554;
        margin-top: 6px;
    }

    .kpi-description {
        font-size: 12px;
        color: #64748B;
        margin-top: 3px;
    }

    /* Assessment workflow */
    .workflow-grid {
        display: grid;
        grid-template-columns: repeat(3, minmax(0, 1fr));
        gap: 14px;
    }

    .workflow-card {
        display: flex;
        align-items: flex-start;
        gap: 12px;
        background: #FFFFFF;
        border: 1px solid #DBE5F5;
        border-radius: 12px;
        padding: 15px;
    }

    .workflow-number {
        width: 34px;
        height: 34px;
        flex-shrink: 0;
        background: #E8F0FF;
        color: #2563EB;
        border-radius: 8px;
        display: flex;
        align-items: center;
        justify-content: center;
        font-weight: 700;
    }

    .workflow-title {
        font-size: 15px;
        font-weight: 650;
        color: #172554;
        margin-bottom: 4px;
    }

    .workflow-description {
        font-size: 13px;
        color: #475569;
        line-height: 1.5;
    }

    /* Research disclaimer */
    .research-notice {
        background: #E8F0FF;
        border-left: 3px solid #2563EB;
        border-radius: 6px;
        padding: 10px 14px;
        font-size: 13px;
        color: #172554;
        line-height: 1.5;
        margin-top: 4px;
    }

    /* Responsive design */
    @media (max-width: 1000px) {
        .kpi-grid {
            grid-template-columns: repeat(2, minmax(0, 1fr));
        }
    }

    @media (max-width: 700px) {
        .workflow-grid {
            grid-template-columns: 1fr;
        }

        .block-container {
            padding-left: 1rem !important;
            padding-right: 1rem !important;
        }
    }

</style>
""")


# ==================================================
# HERO SECTION
# ==================================================

with st.container(border=True, key="hg_hero"):

    left, right = st.columns(
        [1.25, 1],
        gap="medium",
        vertical_alignment="center"
    )

    with left:

        st.html("""
        <div class="hero-title">
            Liver Fibrosis Screening,<br>
            <span class="hero-highlight">
                Powered by Data.
            </span>
        </div>

        <div class="hero-description">
            Explore a machine learning research model using
            clinical biomarkers, demographics and medical
            history to classify liver fibrosis screening
            outcomes.
        </div>
        """)

        button1, button2 = st.columns(2)

        with button1:

            if st.button(
                "Start Assessment",
                type="primary",
                icon=":material/arrow_forward:",
                width="stretch"
            ):
                st.switch_page("pages/risk_assessment.py")

        with button2:

            if st.button(
                "Model Performance",
                icon=":material/monitoring:",
                width="stretch"
            ):
                st.switch_page("pages/model_performance.py")

    with right:

        image_path = (
            Path(__file__).resolve().parents[1]
            / "assets"
            / "home_hero.png"
        )

        if image_path.exists():
            
            encoded_image = base64.b64encode(
                image_path.read_bytes()
                ).decode("utf-8")
            
            st.html(f"""
                <div class="hero-image-container">
                    <img src="data:image/png;base64,{encoded_image}"
                    alt="Liver fibrosis research illustration">
                </div>
            """)


# ==================================================
# PROJECT STATISTICS
# ==================================================

st.html("""
<div class="section-title">Project at a Glance</div>
""")

kpis = [
    ("4,987", "Participants", "Analyzed NHANES records"),
    ("25", "Predictive Features", "Model input variables"),
    ("0.7968", "ROC-AUC", "Held-out test performance"),
    ("70.59%", "Sensitivity", "Held-out test performance")
]

kpi_html = '<div class="kpi-grid">'

for value, label, description in kpis:

    kpi_html += f"""
    <div class="kpi-card">
        <div class="kpi-value">{value}</div>
        <div class="kpi-label">{label}</div>
        <div class="kpi-description">{description}</div>
    </div>
    """

kpi_html += "</div>"

st.html(kpi_html)


# ==================================================
# ASSESSMENT WORKFLOW
# ==================================================

st.html("""
<div class="section-title">How HepatoGuard Works</div>
""")

workflow = [
    (
        "Enter Information",
        "Provide clinical readings and medical history "
        "through the guided assessment."
    ),
    (
        "Review Inputs",
        "Verify measurements and missing information "
        "before generating the assessment."
    ),
    (
        "View Results",
        "Explore the screening classification "
        "and its limitations."
    )
]

workflow_html = '<div class="workflow-grid">'

for number, (title, description) in enumerate(workflow, 1):

    workflow_html += f"""
    <div class="workflow-card">

        <div class="workflow-number">{number}</div>

        <div>
            <div class="workflow-title">{title}</div>
            <div class="workflow-description">{description}</div>
        </div>

    </div>
    """

workflow_html += "</div>"

st.html(workflow_html)


# ==================================================
# RESEARCH DISCLAIMER
# ==================================================

st.html("""
<div class="research-notice">
    <strong>Research & Educational Notice:</strong>
    HepatoGuard is not a clinically validated diagnostic
    tool and does not replace professional medical assessment.
</div>
""")
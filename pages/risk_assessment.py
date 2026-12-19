import streamlit as st
import pandas as pd
import numpy as np
import joblib
import json
import hashlib
from pathlib import Path


# ==================================================
# LOAD TRAINED MODEL
# ==================================================

@st.cache_resource
def load_model():

    model_path = (
        Path(__file__).resolve().parents[1]
        / "HepatoGuard_Model.pkl"
    )

    return joblib.load(model_path)


artifact = load_model()

model = artifact["model"]
threshold = artifact["threshold"]
required_features = artifact["features"]


# ==================================================
# ASSESSMENT FIELD CONFIGURATION
# ==================================================

groups = [
    (
        "Profile",
        "Demographics & Body Measurements",
        [
            ("Age_years", "Age (years — enter 80 for 80+)"),
            ("Sex_code", "Sex"),
            ("BMI_kg_m2", "Body Mass Index (BMI, kg/m²)"),
            ("Waist_cm", "Waist Circumference (cm)")
        ]
    ),
    (
        "Liver",
        "Liver Biomarkers",
        [
            ("ALT_U_L", "Alanine Aminotransferase (ALT, U/L)"),
            ("AST_U_L", "Aspartate Aminotransferase (AST, U/L)"),
            ("ALP_U_L", "Alkaline Phosphatase (ALP, U/L)"),
            ("GGT_U_L", "Gamma-Glutamyl Transferase (GGT, U/L)"),
            ("Albumin_g_dL", "Serum Albumin (g/dL)"),
            ("Bilirubin_mg_dL", "Total Bilirubin (mg/dL)"),
            ("Total_Protein_g_dL", "Total Serum Protein (g/dL)")
        ]
    ),
    (
        "Metabolic",
        "Metabolic & Renal Profile",
        [
            ("Glucose_mg_dL", "Blood Glucose (mg/dL)"),
            ("HbA1c_pct", "Glycated Hemoglobin (HbA1c, %)"),
            ("Creatinine_mg_dL", "Serum Creatinine (mg/dL)"),
            ("Total_Cholesterol_mg_dL", "Total Cholesterol (mg/dL)"),
            ("HDL_mg_dL", "HDL Cholesterol (mg/dL)"),
            ("Triglycerides_mg_dL", "Triglycerides (mg/dL)")
        ]
    ),
    (
        "CBC",
        "Complete Blood Count",
        [
            ("Platelets_1000_uL", "Platelet Count (×10³/µL)"),
            ("WBC_1000_uL", "White Blood Cell Count (×10³/µL)"),
            ("Hemoglobin_g_dL", "Hemoglobin (g/dL)")
        ]
    ),
    (
        "History",
        "Medical & Lifestyle History",
        [
            ("Diabetes_History_code", "Diagnosed Diabetes History"),
            ("Hypertension_History_code", "Diagnosed Hypertension History"),
            ("Ever_Alcohol_code", "Ever Consumed Alcohol"),
            ("Alcohol_Frequency_code", "Alcohol Frequency — Past 12 Months"),
            ("Ever_100_Cigarettes_code", "Smoked at Least 100 Cigarettes in Lifetime")
        ]
    )
]

labels = {
    name: label
    for _, _, fields in groups
    for name, label in fields
}


# ==================================================
# CATEGORICAL CODE MAPPING
# ==================================================

yes_no_unknown = {
    1: "Yes",
    2: "No",
    -1: "Unknown / Prefer not to answer"
}

category_options = {

    "Sex_code": {
        1: "Male",
        2: "Female"
    },

    "Diabetes_History_code": {
        1: "Yes",
        2: "No",
        3: "Borderline / Prediabetes",
        -1: "Unknown / Prefer not to answer"
    },

    "Hypertension_History_code": yes_no_unknown,

    "Ever_Alcohol_code": yes_no_unknown,

    "Ever_100_Cigarettes_code": yes_no_unknown,

    "Alcohol_Frequency_code": {
        0: "None in past year",
        1: "Every day",
        2: "Nearly every day",
        3: "3–4 times/week",
        4: "2 times/week",
        5: "Once/week",
        6: "2–3 times/month",
        7: "Once/month",
        8: "7–11 times/year",
        9: "3–6 times/year",
        10: "1–2 times/year",
        -1: "Unknown / Prefer not to answer"
    }
}


# ==================================================
# FIELD GUIDANCE
# ==================================================

field_help = {
    "Age_years": (
        "Enter age in completed years. Adults only (18+). "
        "Enter 80 for age 80 or above, matching the training dataset."
    ),
    "Sex_code": (
        "Select Male or Female, the two categories available "
        "in the training dataset."
    ),
    "BMI_kg_m2": (
        "Enter BMI in kg/m², if known, or use the calculator "
        "above to calculate it from measured height and weight."
    ),
    "Waist_cm": "Enter measured waist circumference in centimeters, not inches.",
    "ALT_U_L": "Find ALT (also called SGPT) in the laboratory report. Enter the result in U/L.",
    "AST_U_L": "Find AST (also called SGOT) in the laboratory report. Enter the result in U/L.",
    "ALP_U_L": "Find alkaline phosphatase (ALP) in the laboratory report. Enter the result in U/L.",
    "GGT_U_L": "Find gamma-glutamyl transferase (GGT) in the laboratory report. Enter the result in U/L.",
    "Albumin_g_dL": "Enter serum albumin from the laboratory report in g/dL.",
    "Bilirubin_mg_dL": "Enter total bilirubin, not direct or indirect bilirubin, in mg/dL.",
    "Total_Protein_g_dL": "Enter total serum protein from the report in g/dL.",
    "Glucose_mg_dL": "Enter the reported blood glucose measurement in mg/dL. Do not assume the result is fasting.",
    "HbA1c_pct": "Enter glycated hemoglobin (HbA1c) as a percentage (%), not mmol/mol.",
    "Creatinine_mg_dL": "Enter serum creatinine from the laboratory report in mg/dL.",
    "Total_Cholesterol_mg_dL": "Enter total cholesterol from the lipid report in mg/dL.",
    "HDL_mg_dL": "Enter HDL cholesterol (HDL-C) from the lipid report in mg/dL, not LDL cholesterol.",
    "Triglycerides_mg_dL": "Enter triglycerides from the lipid report in mg/dL.",
    "Platelets_1000_uL": (
        "Enter the platelet count in thousands per microliter "
        "(×10³/µL). For example, 250,000/µL is entered as 250."
    ),
    "WBC_1000_uL": (
        "Enter the total white blood cell count in thousands per "
        "microliter (×10³/µL). For example, 6,500/µL is entered as 6.5."
    ),
    "Hemoglobin_g_dL": "Enter hemoglobin (Hb or Hgb) from the CBC report in g/dL.",
    "Diabetes_History_code": "Select the reported history of diagnosed diabetes. Use Unknown if the history is unavailable.",
    "Hypertension_History_code": "Select the reported history of diagnosed high blood pressure.",
    "Ever_Alcohol_code": "Select the reported lifetime alcohol history, following the original survey definition.",
    "Alcohol_Frequency_code": "Select the frequency of alcohol consumption over the past 12 months, not the quantity consumed.",
    "Ever_100_Cigarettes_code": "Select Yes if at least 100 cigarettes have been smoked over the entire lifetime, even if the individual has since quit."
}


# ==================================================
# VALIDATE MODEL INPUT SCHEMA
# ==================================================

encoder = (
    model.named_steps["preprocessor"]
    .named_transformers_["categorical"]
)

model_categories = {
    name: set(values)
    for name, values in zip(
        encoder.feature_names_in_,
        encoder.categories_
    )
}

expected_categories = {
    name: set(options)
    for name, options in category_options.items()
}

if (
    set(labels) != set(required_features)
    or model_categories != expected_categories
):

    st.error("Assessment fields do not match the saved model schema.")
    st.stop()


# ==================================================
# TRAINING-DATA RANGE AND UNIT CHECKS
# ==================================================

# These are empirical data checks, NOT clinical reference ranges.
# Export the reference file from the original X_train in Jupyter.
range_path = Path(__file__).resolve().parents[1] / "assets" / "training_ranges.json"

try:
    reference = json.loads(range_path.read_text(encoding="utf-8"))
    training_ranges = reference["ranges"]
    if (
        reference["source"] != "X_train"
        or reference["training_rows"] != 3989
        or set(training_ranges) != set(required_features) - set(category_options)
    ):
        raise ValueError("Unexpected training reference schema.")
    for stats in training_ranges.values():
        bounds = [float(stats[k]) for k in ("min", "p01", "p99", "max")]
        if not np.isfinite(bounds).all() or bounds != sorted(bounds):
            raise ValueError("Invalid training reference bounds.")
except (OSError, ValueError, KeyError, TypeError):
    st.error(
        "Training-data reference is missing or invalid. "
        "Export assets/training_ranges.json from the original X_train "
        "before generating assessments."
    )
    st.stop()


# Only unambiguous dimensional conversions are suggested as unit checks.
# A suggestion is NOT proof of a unit error and values are never converted automatically.
unit_checks = {
    "Waist_cm": [(2.54, "inches instead of cm")],
    "Platelets_1000_uL": [(0.001, "cells/µL instead of ×10³/µL")],
    "WBC_1000_uL": [(0.001, "cells/µL instead of ×10³/µL")],
    "Albumin_g_dL": [(0.1, "g/L instead of g/dL")],
    "Total_Protein_g_dL": [(0.1, "g/L instead of g/dL")],
    "Hemoglobin_g_dL": [(0.1, "g/L instead of g/dL")],
}


def measurement_warning(name, value):
    if name not in training_ranges or value is None:
        return None

    stats = training_ranges[name]
    v = float(value)
    if not np.isfinite(v):
        return {"feature": name, "message": f"{labels[name]}: non-finite input.", "priority": True}

    low, p01, p99, high = (float(stats[k]) for k in ("min", "p01", "p99", "max"))

    if p01 <= v <= p99:
        return None

    outside = v < low or v > high
    if outside:
        reason = f"Outside the observed training range ({low:.4g}–{high:.4g})."
    else:
        reason = f"Outside the middle 98% of training readings ({p01:.4g}–{p99:.4g})."

    hints = [
        unit for factor, unit in unit_checks.get(name, [])
        if p01 <= v * factor <= p99
    ]
    if hints:
        reason += " Possible unit mismatch: check whether the report uses " + " or ".join(hints) + "."
    else:
        reason += " Check the value and report units."

    return {
        "feature": name,
        "message": f"{labels[name]}: entered {v:.4g}. {reason}",
        "priority": outside or bool(hints)
    }


# ==================================================
# SESSION STATE
# ==================================================

if "hg_step" not in st.session_state:
    st.session_state.hg_step = 0

if "hg_inputs" not in st.session_state:
    st.session_state.hg_inputs = {
        feature: None for feature in required_features
    }

answers = st.session_state.hg_inputs

step = st.session_state.hg_step


def reset_assessment():

    for key in list(st.session_state.keys()):

        if key.startswith("_hg_") or key in [
            "hg_step", "hg_inputs", "hg_result"
        ]:

            del st.session_state[key]


def move_to(new_step):

    st.session_state.hg_step = new_step
    st.rerun()


# ==================================================
# MISSING VALUE POLICY
# ==================================================

required_numerical = {
    "Age_years",
    "Albumin_g_dL",
    "Platelets_1000_uL",
    "WBC_1000_uL",
    "Hemoglobin_g_dL"
}

max_missing_numerical = 2


# ==================================================
# ASSESSMENT PAGE STYLING
# ==================================================

st.html("""
<style>

    [data-testid="stMainBlockContainer"] {
        padding-top: 3.8rem !important;
        padding-left: 2.5rem !important;
        padding-right: 2.5rem !important;
        padding-bottom: 1rem !important;
    }

    .assessment-title {
        font-size: 34px;
        font-weight: 750;
        color: #172554;
        margin-bottom: 4px;
    }

    .assessment-subtitle {
        color: #64748B;
        font-size: 15px;
        margin-bottom: 12px;
    }

    .stepper {
        display: grid;
        grid-template-columns: repeat(6, minmax(0, 1fr));
        gap: 10px;
        margin-bottom: 8px;
    }

    .step-item {
        text-align: center;
        padding: 12px 5px;
        background: #FFFFFF;
        border: 1px solid #DBE5F5;
        border-radius: 12px;
    }

    .step-circle {
        width: 34px;
        height: 34px;
        margin: 0 auto 7px;
        border-radius: 50%;
        background: #E8F0FF;
        color: #64748B;
        display: flex;
        align-items: center;
        justify-content: center;
        font-weight: 700;
    }

    .step-label {
        font-size: 13px;
        font-weight: 600;
        color: #64748B;
    }

    .step-item.active {
        border: 2px solid #2563EB;
        background: #E8F0FF;
    }

    .step-item.active .step-circle {
        background: #2563EB;
        color: #FFFFFF;
    }

    .step-item.active .step-label {
        color: #2563EB;
    }

    .step-item.completed .step-circle {
        background: #16A34A;
        color: #FFFFFF;
    }

    .st-key-hg_assessment_card {
        background: #FFFFFF;
        border-radius: 16px;
        padding: 18px;
    }

    .form-title {
        font-size: 24px;
        font-weight: 700;
        color: #172554;
        margin-bottom: 5px;
    }

    .form-description {
        font-size: 14px;
        color: #64748B;
        margin-bottom: 14px;
    }

    .st-key-hg_assessment_card
    [data-testid="stWidgetLabel"] p {
        font-size: 16px;
        font-weight: 600;
        color: #172554;
    }

    .assessment-notice {
        background: #E8F0FF;
        border-left: 3px solid #2563EB;
        padding: 10px 14px;
        border-radius: 6px;
        font-size: 13px;
        color: #172554;
    }

    @media (max-width: 700px) {
        .stepper {
            grid-template-columns: repeat(3, minmax(0, 1fr));
        }

        [data-testid="stMainBlockContainer"] {
            padding-left: 1rem !important;
            padding-right: 1rem !important;
        }
    }

</style>
""")


# ==================================================
# PAGE HEADER
# ==================================================

st.html("""
<div class="assessment-title">New Risk Assessment</div>

<div class="assessment-subtitle">
    Complete the guided assessment using actual measurements and
    reported medical history. Do not guess laboratory readings.
</div>
""")


# ==================================================
# INTERACTIVE PROGRESS INDICATOR
# ==================================================

step_names = [
    "Profile",
    "Liver",
    "Metabolic",
    "CBC",
    "History",
    "Review"
]

stepper_html = '<div class="stepper">'

for i, name in enumerate(step_names):

    status = (
        "completed" if i < step
        else "active" if i == step
        else ""
    )

    symbol = "✓" if i < step else str(i + 1)

    stepper_html += f"""
    <div class="step-item {status}">
        <div class="step-circle">{symbol}</div>
        <div class="step-label">{name}</div>
    </div>
    """

stepper_html += "</div>"

st.html(stepper_html)


# ==================================================
# INPUT FIELD FUNCTION
# ==================================================

def render_field(name, label):

    widget_key = f"_hg_{name}"
    old_value = answers[name]

    required = (
        name in required_numerical
        or name in category_options
    )

    display_label = f"{label} *" if required else f"{label} (optional)"

    guidance = (
        "Select a response."
        if name in category_options
        else "Required measurement."
        if required
        else "Leave blank only if genuinely unavailable."
    )

    tooltip = f"{field_help[name]} {guidance}"

    if widget_key not in st.session_state:
        st.session_state[widget_key] = old_value

    if name in category_options:

        options = category_options[name]

        value = st.selectbox(
            display_label,
            options=list(options),
            format_func=options.get,
            index=None,
            placeholder="Select response",
            key=widget_key,
            help=tooltip
        )

    elif name == "Age_years":

        value = st.number_input(
            display_label,
            min_value=18,
            max_value=80,
            value=None,
            step=1,
            placeholder="Enter age",
            key=widget_key,
            help=tooltip
        )

    else:

        value = st.number_input(
            display_label,
            min_value=0.01,
            value=None,
            step=0.01,
            format="%.2f",
            placeholder="Enter measurement",
            key=widget_key,
            help=tooltip
        )

    if old_value != value:
        st.session_state.pop("hg_result", None)

    answers[name] = value

    warning = measurement_warning(name, value)
    if warning and warning["priority"]:
        st.warning(warning["message"])


# ==================================================
# OPTIONAL BMI CALCULATOR
# ==================================================

def render_bmi_calculator():

    # Render before the BMI input widget so that applying a value
    # can update its session state in the same run.
    with st.expander("Calculate BMI from measured height and weight"):

        st.caption(
            "Optional: calculate BMI if you do not already know it. "
            "Height and weight are not additional model inputs."
        )

        height_col, weight_col = st.columns(2)

        with height_col:
            height = st.number_input(
                "Height (cm)",
                min_value=0.01,
                value=None,
                step=0.1,
                format="%.2f",
                placeholder="Enter measured height",
                key="_hg_bmi_height_cm"
            )

        with weight_col:
            weight = st.number_input(
                "Weight (kg)",
                min_value=0.01,
                value=None,
                step=0.1,
                format="%.2f",
                placeholder="Enter measured weight",
                key="_hg_bmi_weight_kg"
            )

        calculated_bmi = None

        if (
            height is not None and weight is not None
            and np.isfinite(height) and np.isfinite(weight)
            and height > 0 and weight > 0
        ):
            candidate = round(weight / ((height / 100) ** 2), 2)
            if np.isfinite(candidate) and candidate >= 0.01:
                calculated_bmi = float(candidate)

        if calculated_bmi is not None:

            st.metric("Calculated BMI (kg/m²)", f"{calculated_bmi:.2f}")

        if st.button(
            "Use Calculated BMI",
            icon=":material/calculate:",
            disabled=calculated_bmi is None,
            key="_hg_apply_bmi",
            width="stretch"
        ):

            if answers["BMI_kg_m2"] != calculated_bmi:
                st.session_state.pop("hg_result", None)

            answers["BMI_kg_m2"] = calculated_bmi
            st.session_state["_hg_BMI_kg_m2"] = calculated_bmi

            st.success("Calculated BMI applied to the assessment.")


# ==================================================
# INPUT VALIDATION
# ==================================================

def validate_fields(fields):

    errors = []

    for name in fields:

        if (
            name in required_numerical
            or name in category_options
        ) and answers[name] is None:

            errors.append(f"Please complete: {labels[name]}")

    # Check alcohol response consistency

    if "Ever_Alcohol_code" in fields:

        history = answers["Ever_Alcohol_code"]
        frequency = answers["Alcohol_Frequency_code"]

        if history == 2 and frequency != 0:

            errors.append(
                "If alcohol history is No, select "
                "'None in past year' for alcohol frequency."
            )

        elif (
            history == -1
            and frequency is not None
            and 1 <= frequency <= 10
        ):

            errors.append(
                "Reported alcohol consumption requires "
                "a Yes response for lifetime alcohol history."
            )

    return errors


# ==================================================
# GUIDED ASSESSMENT STEPS
# ==================================================

if step < 5:

    _, title, fields = groups[step]

    with st.container(
        border=True,
        key="hg_assessment_card"
    ):

        st.html(f"""
        <div class="form-title">{title}</div>
        <div class="form-description">
            Step {step + 1} of 6 · {len(fields)} input fields
        </div>
        """)

        st.caption(
            "Required fields are marked with an asterisk. Optional measurements may be left blank "
            "only if unavailable (maximum two across the assessment). "
            "Use the help icons for guidance and check measurement units."
        )

        if step == 0:
            render_bmi_calculator()

        columns = st.columns(2, gap="large")

        for i, (name, label) in enumerate(fields):

            with columns[i % 2]:
                render_field(name, label)

        st.divider()

        previous_col, reset_col, next_col = st.columns(3)

        with previous_col:

            if st.button(
                "Previous",
                icon=":material/arrow_back:",
                disabled=(step == 0),
                width="stretch"
            ):

                move_to(step - 1)

        with reset_col:

            st.button(
                "Reset Assessment",
                icon=":material/restart_alt:",
                width="stretch",
                on_click=reset_assessment
            )

        with next_col:

            if st.button(
                "Next Step" if step < 4 else "Review Inputs",
                type="primary",
                icon=":material/arrow_forward:",
                width="stretch"
            ):

                errors = validate_fields(
                    [name for name, _ in fields]
                )

                if errors:

                    for error in errors:
                        st.error(error)

                else:
                    move_to(step + 1)


# ==================================================
# FINAL REVIEW AND MODEL PREDICTION
# ==================================================

else:

    with st.container(
        border=True,
        key="hg_assessment_card"
    ):

        st.html("""
        <div class="form-title">Review Assessment</div>

        <div class="form-description">
            Verify your information before generating
            the screening assessment.
        </div>
        """)

        review_rows = []

        for name in required_features:

            value = answers[name]

            if value is None:
                display_value = "Not available"

            elif name in category_options:
                display_value = category_options[name][value]

            else:
                display_value = str(value)

            review_rows.append({
                "Clinical Feature": labels[name],
                "Entered Value": display_value
            })

        st.dataframe(
            pd.DataFrame(review_rows),
            hide_index=True,
            width="stretch",
            height=330
        )

        missing = [
            name
            for name in required_features
            if name not in category_options
            and answers[name] is None
        ]

        if missing:

            st.warning(
                f"{len(missing)} numerical measurement(s) "
                "are unavailable. Missing values will be "
                "imputed using the trained model pipeline."
            )

        range_warnings = [
            warning
            for name in required_features
            if (warning := measurement_warning(name, answers[name])) is not None
        ]

        st.caption(
            "Data checks compare numerical inputs with the original training data. "
            "They are not medical reference intervals and passing them does not "
            "establish that an input is correct."
        )

        acknowledged = True

        if range_warnings:
            st.warning(
                f"{len(range_warnings)} measurement(s) need verification. "
                "Check the original report and units. The model may be unreliable "
                "for unusual or out-of-range values."
            )
            with st.expander("Review data range and unit warnings", expanded=True):
                for warning in range_warnings:
                    st.write(warning["message"])

            # A new input set requires fresh acknowledgement.
            fingerprint = hashlib.sha256(
                repr([(name, answers[name]) for name in required_features]).encode()
            ).hexdigest()[:16]

            acknowledged = st.checkbox(
                "I have verified the flagged values and their units against the source information.",
                key=f"_hg_range_ack_{fingerprint}"
            )

        previous_col, reset_col, predict_col = st.columns(3)

        with previous_col:

            if st.button(
                "Previous",
                width="stretch"
            ):
                move_to(4)

        with reset_col:

            st.button(
                "Reset Assessment",
                width="stretch",
                on_click=reset_assessment
            )

        with predict_col:

            if st.button(
                "Generate Assessment",
                type="primary",
                width="stretch"
            ):

                errors = validate_fields(required_features)

                if not acknowledged:
                    errors.append("Verify the data-range warnings before generating the assessment.")

                if any(
                    answers[name] is not None
                    and name not in category_options
                    and not np.isfinite(float(answers[name]))
                    for name in required_features
                ):
                    errors.append("All entered numerical values must be finite.")

                if len(missing) > max_missing_numerical:

                    errors.append(
                        "Please provide additional measurements. "
                        "This prototype permits a maximum of "
                        "two unavailable numerical readings."
                    )

                if errors:

                    for error in errors:
                        st.error(error)

                else:

                    input_data = pd.DataFrame(
                        [{
                            name: (
                                np.nan if answers[name] is None
                                else answers[name]
                            )
                            for name in required_features
                        }]
                    )

                    score = float(
                        model.predict_proba(input_data)[0, 1]
                    )

                    prediction = int(score >= threshold)

                    st.session_state.hg_result = {
                        "prediction": prediction,
                        "score": score,
                        "threshold": threshold,
                        "inputs": answers.copy(),
                        "missing": missing,
                        "review_rows": review_rows,
                        "range_warnings": [w["message"] for w in range_warnings],
                        "missing_labels": [labels[name] for name in missing],
                        "unknown_labels": [
                            labels[name] for name in category_options
                            if answers[name] == -1
                        ],
                        "range_reference": "Original X_train · 3,989 rows"
                    }

                    st.switch_page("pages/results.py")


# ==================================================
# RESEARCH NOTICE
# ==================================================

st.html("""
<div class="assessment-notice">
    <strong>Research & Educational Notice:</strong>
    This assessment is an experimental machine learning
    classification, not a medical diagnosis.
</div>
""")
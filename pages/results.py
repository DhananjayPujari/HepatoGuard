import html
import math
import pandas as pd
import streamlit as st

# HepatoGuard — assessment results
# Scores are model outputs, not calibrated individual disease probabilities.

st.html("""
<style>
[data-testid="stMainBlockContainer"] {
    padding-top: 3.8rem !important;
    padding-left: 2.5rem !important;
    padding-right: 2.5rem !important;
    padding-bottom: 1rem !important;
}
.hg-result-title {font-size:34px;font-weight:750;color:#172554;margin:0;}
.hg-result-subtitle {font-size:15px;color:#475569;margin:4px 0 8px;}
.hg-result-banner {display:flex;gap:18px;align-items:center;padding:20px 24px;
    border:1px solid;border-left:5px solid;border-radius:14px;}
.hg-result-symbol {display:flex;align-items:center;justify-content:center;flex-shrink:0;
    border-radius:12px;height:50px;width:50px;font-size:28px;font-weight:750;}
.hg-result-main {font-size:26px;font-weight:750;line-height:1.25;}
.hg-result-copy {font-size:15px;color:#475569;line-height:1.5;margin-top:5px;}
.hg-kpis {display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:14px;}
.hg-kpi {padding:15px 18px;background:white;border:1px solid #DBE5F5;
    border-top:3px solid #2563EB;border-radius:12px;}
.hg-kpi-label {font-size:13px;color:#475569;font-weight:600;}
.hg-kpi-value {font-size:28px;font-weight:750;color:#2563EB;margin:4px 0;}
.hg-kpi-foot {font-size:12px;color:#64748B;}
.hg-score-card {padding:18px 20px;background:#fff;border:1px solid #DBE5F5;border-radius:14px;}
.hg-score-heading {font-size:19px;font-weight:700;color:#172554;}
.hg-score-plot {position:relative;margin:36px 9px 25px;height:14px;border-radius:8px;}
.hg-score-line {position:absolute;top:-7px;bottom:-7px;border-left:2px dashed #475569;}
.hg-score-marker {position:absolute;top:50%;transform:translate(-50%,-50%);
    width:19px;height:19px;border:3px solid white;border-radius:50%;box-shadow:0 0 0 1px #475569;}
.hg-score-marker-label {position:absolute;bottom:22px;transform:translateX(-50%);font-weight:700;font-size:13px;}
.hg-axis {display:flex;justify-content:space-between;color:#64748B;font-size:12px;margin-top:5px;}
.hg-legend {display:flex;gap:20px;flex-wrap:wrap;font-size:13px;color:#475569;margin-top:10px;}
.hg-notice {background:#E8F0FF;border-left:3px solid #2563EB;border-radius:7px;
    padding:11px 14px;font-size:13px;color:#172554;line-height:1.45;}
@media(max-width:700px) {
    .hg-kpis {grid-template-columns:1fr;}
    [data-testid="stMainBlockContainer"] {padding-left:1rem !important;padding-right:1rem !important;}
    .hg-result-main {font-size:21px;}
}
</style>
<div class="hg-result-title">Assessment Results</div>
<div class="hg-result-subtitle">Review the screening classification, model score and input quality.</div>
""")


def new_assessment():
    for key in list(st.session_state):
        if key.startswith("_hg_") or key in ("hg_step", "hg_inputs", "hg_result"):
            del st.session_state[key]


def edit_assessment():
    st.session_state.pop("hg_result", None)
    st.session_state.hg_step = 0


result = st.session_state.get("hg_result")
if result is None or "review_rows" not in result:
    st.info("Generate a new assessment using the guided Risk Assessment page to view the results.")
    if st.button("Go to Risk Assessment", type="primary", icon=":material/arrow_forward:"):
        st.switch_page("pages/risk_assessment.py")
    st.caption("Research and educational prototype — not a medical diagnosis.")
    st.stop()

score = float(result["score"])
threshold = float(result["threshold"])
if not (math.isfinite(score) and math.isfinite(threshold) and 0 <= score <= 1 and 0 <= threshold <= 1):
    st.error("The saved assessment contains an invalid score. Please generate it again.")
    st.stop()

positive = score >= threshold
title = "Positive Screening Classification" if positive else "Negative Screening Classification"
description = (
    "The model score meets or exceeds the decision threshold."
    if positive else "The model score is below the decision threshold. This does not rule out fibrosis."
)
color = "#B45309" if positive else "#1D4ED8"
background = "#FFF7ED" if positive else "#EFF6FF"
border = "#FDBA74" if positive else "#93C5FD"
symbol = "!" if positive else "−"
review_rows = result["review_rows"]
missing = result.get("missing_labels", result.get("missing", []))
unknown = result.get("unknown_labels", [])
warnings = result.get("range_warnings", [])
provided = len(review_rows) - len(missing)
reference = result.get("range_reference", "Training-data reference")

st.html(f"""
<div class="hg-result-banner" style="background:{background};border-color:{border};border-left-color:{color}">
    <div class="hg-result-symbol" style="background:{border};color:{color}">{symbol}</div>
    <div><div class="hg-result-main" style="color:{color}">{title}</div>
    <div class="hg-result-copy">{description}</div></div>
</div>
<div class="hg-kpis" style="margin-top:14px">
    <div class="hg-kpi"><div class="hg-kpi-label">Model score</div>
        <div class="hg-kpi-value">{score:.4f}</div><div class="hg-kpi-foot">Uncalibrated classifier output</div></div>
    <div class="hg-kpi"><div class="hg-kpi-label">Decision threshold</div>
        <div class="hg-kpi-value">{threshold:.4f}</div><div class="hg-kpi-foot">F2-optimized cutoff</div></div>
    <div class="hg-kpi"><div class="hg-kpi-label">Inputs provided</div>
        <div class="hg-kpi-value">{provided}/{len(review_rows)}</div><div class="hg-kpi-foot">{len(missing)} missing numerical · {len(unknown)} unknown responses</div></div>
</div>
""")

if warnings:
    st.warning(
        f"{len(warnings)} input(s) triggered training-data range or unit checks. "
        "The classification may be unreliable for unusual measurements."
    )
    with st.expander("View verified input warnings"):
        for w in warnings:
            st.write(w)
if missing:
    st.warning("Numerical inputs imputed by the model pipeline: " + ", ".join(missing))
if unknown:
    st.info("History responses encoded as unknown: " + ", ".join(unknown))

left, right = st.columns([1.55, 1], gap="medium")

with left:
    tpos = 100 * threshold
    spos = 100 * score
    # Keep the marker label comfortably inside the card at either endpoint.
    label_pos = min(94, max(6, spos))
    st.html(f"""
    <div class="hg-score-card">
      <div class="hg-score-heading">Classification score</div>
      <div class="hg-score-plot" role="img"
        aria-label="Model score {score:.4f}; decision threshold {threshold:.4f}"
        style="background:linear-gradient(to right,#BFDBFE 0%,#BFDBFE {tpos}%,#FED7AA {tpos}%,#FED7AA 100%)">
        <div class="hg-score-line" style="left:{tpos}%"></div>
        <span class="hg-score-marker-label" style="left:{label_pos}%;color:{color}">{score:.4f}</span>
        <span class="hg-score-marker" style="left:{spos}%;background:{color}"></span>
      </div>
      <div class="hg-axis"><span>0</span><span>1</span></div>
      <div class="hg-legend"><span>● Below threshold (blue)</span><span>● At or above threshold (amber)</span></div>
      <div class="hg-result-copy">Dashed line: cutoff {threshold:.4f}. The score is not a calibrated probability of liver fibrosis.</div>
    </div>
    """)

with right:
    st.html("""
    <div class="hg-score-card">
      <div class="hg-score-heading">Assessment model</div>
      <div class="hg-result-copy"><strong>Tuned Logistic Regression</strong></div>
      <div class="hg-result-copy">25 original input features<br>
      F2-score optimized decision threshold<br>
      Held-out test ROC-AUC: 0.7968<br>
      Held-out test sensitivity: 70.59%</div>
      <div class="hg-result-copy">Research model; no independent external clinical validation.</div>
    </div>
    """)

with st.expander("Review submitted information"):
    st.dataframe(pd.DataFrame(review_rows), hide_index=True, width="stretch", height=330)
    st.caption("Input-quality reference: " + reference + ". These are training-data ranges, not medical reference intervals.")

notice = (
    "Research and educational prototype. The target is a cross-sectional screening proxy; "
    "neither classification confirms or excludes liver fibrosis. The model has not been "
    "independently clinically validated, and the model score is not an individual disease probability."
)


def make_report():
    # Self-contained HTML: can be opened offline or printed/saved as PDF by the browser.
    e = html.escape
    rows = "".join(
        f"<tr><td>{e(str(r['Clinical Feature']))}</td><td>{e(str(r['Entered Value']))}</td></tr>"
        for r in review_rows
    )
    quality = []
    if missing:
        quality.append("Imputed numerical inputs: " + ", ".join(missing))
    if unknown:
        quality.append("Unknown history responses: " + ", ".join(unknown))
    quality.extend(warnings)
    if not quality:
        quality.append("No missing numerical inputs, unknown responses or training-data warnings detected.")
    items = "".join(f"<li>{e(str(x))}</li>" for x in quality)
    return f"""<!doctype html>
<html lang="en"><head><meta charset="utf-8"><title>HepatoGuard Assessment Report</title>
<style>
body{{font-family:Arial,sans-serif;color:#172554;max-width:880px;margin:40px auto;padding:0 24px;line-height:1.5}}
h1,h2{{color:#172554}} .banner{{background:{background};color:{color};border-left:5px solid {color};padding:16px}}
table{{border-collapse:collapse;width:100%}} th,td{{padding:8px 10px;border:1px solid #CBD5E1;text-align:left}}
th{{background:#E8F0FF}} .notice{{background:#EFF6FF;padding:14px}} @media print{{body{{margin:0;padding:0}} tr{{break-inside:avoid}}}}
</style></head><body>
<h1>HepatoGuard — Assessment Report</h1>
<p>Research and educational prototype</p>
<div class="banner"><h2>{e(title)}</h2><p>{e(description)}</p></div>
<h2>Model output</h2><p>Model: Tuned Logistic Regression<br>Model score: {score:.4f}<br>
Decision threshold: {threshold:.4f}<br>Inputs provided: {provided}/{len(review_rows)}</p>
<p>The score is an uncalibrated classifier output, not an individual disease probability.</p>
<h2>Input quality</h2><p>{e(reference)} — empirical data checks; not medical reference intervals.</p>
<ul>{items}</ul>
<h2>Submitted information</h2><table><thead><tr><th>Clinical feature</th><th>Entered value</th></tr></thead>
<tbody>{rows}</tbody></table>
<p class="notice">{e(notice)}</p>
<p>This report contains the submitted measurements. Store and share only as appropriate.</p>
</body></html>"""


st.html(f'<div class="hg-notice"><strong>Research &amp; Educational Notice:</strong> {html.escape(notice)}</div>')
a, b, c = st.columns(3)
with a:
    if st.button("Edit Assessment", icon=":material/edit:", width="stretch"):
        edit_assessment()
        st.switch_page("pages/risk_assessment.py")
with b:
    st.download_button(
        "Download Report (HTML)",
        data=make_report().encode("utf-8"),
        file_name="HepatoGuard_Assessment_Report.html",
        mime="text/html",
        icon=":material/download:",
        width="stretch"
    )
with c:
    if st.button("Start New Assessment", type="primary", icon=":material/restart_alt:", width="stretch"):
        new_assessment()
        st.switch_page("pages/risk_assessment.py")

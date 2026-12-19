import streamlit as st

# HepatoGuard — About page
# Uses the same Modern Medical Blue visual system as the rest of the app.
# No dependencies or model changes required.

st.html("""
<style>
[data-testid="stMainBlockContainer"] {
    padding-top:3.8rem!important;
    padding-left:2.5rem!important;
    padding-right:2.5rem!important;
    padding-bottom:1rem!important;
}
.hg-about-title {font-size:34px;font-weight:750;color:#172554;margin:0 0 4px}
.hg-about-subtitle {font-size:15px;color:#475569;margin-bottom:15px}
.hg-about-hero {
    background:linear-gradient(110deg,#172554 0%,#1E3A8A 65%,#155E75 100%);
    color:#fff;border-radius:16px;padding:22px 26px;
    display:grid;grid-template-columns:1.7fr 1fr;gap:24px;align-items:center;
}
.hg-about-brand {font-size:28px;font-weight:750;line-height:1.2;margin-bottom:8px}
.hg-about-brand span {color:#67E8F9}
.hg-about-hero p {font-size:15px;line-height:1.6;margin:0;color:#E0EAFF}
.hg-about-meta {border-left:1px solid #ffffff40;padding-left:24px}
.hg-about-meta div {font-size:13px;color:#DBEAFE;margin-bottom:6px}
.hg-about-meta strong {font-size:16px;color:#fff}
.hg-about-grid {display:grid;grid-template-columns:1fr 1fr;gap:14px;margin-top:14px}
.hg-about-card {background:#fff;border:1px solid #DBE5F5;border-radius:14px;padding:17px 20px}
.hg-about-card h2 {font-size:20px;line-height:1.3;color:#172554;margin:0 0 10px;font-weight:700}
.hg-about-card p {font-size:14px;line-height:1.55;color:#475569;margin:0 0 8px}
.hg-about-card ul {padding-left:19px;margin:6px 0;color:#475569;font-size:14px;line-height:1.6}
.hg-about-card li {margin:3px 0}
.hg-about-card strong {color:#172554}
.hg-about-card a {color:#2563EB;text-decoration:none;font-weight:650;font-size:14px}
.hg-about-card a:hover {text-decoration:underline}
.hg-about-tags {display:flex;flex-wrap:wrap;gap:7px;margin-top:10px}
.hg-about-tags span {font-size:12px;color:#1E40AF;background:#E8F0FF;border:1px solid #DBEAFE;
    padding:5px 10px;border-radius:7px;font-weight:600}
.hg-about-notice {background:#FFF7ED;border-left:3px solid #D97706;border-radius:7px;
    padding:11px 14px;margin-top:14px;color:#78350F;font-size:13px;line-height:1.5}
@media(max-width:850px) {
    [data-testid="stMainBlockContainer"] {padding-left:1rem!important;padding-right:1rem!important}
    .hg-about-grid,.hg-about-hero {grid-template-columns:1fr}
    .hg-about-meta {border-left:0;border-top:1px solid #ffffff40;padding:14px 0 0}
}
</style>

<div class="hg-about-title">About HepatoGuard</div>
<div class="hg-about-subtitle">Project purpose, research methodology and responsible use.</div>

<section class="hg-about-hero">
  <div>
    <div class="hg-about-brand">Hepato<span>Guard</span></div>
    <p>Silent Liver Fibrosis Risk Prediction Using Machine Learning</p>
    <p style="margin-top:8px">A research and educational prototype exploring whether routinely collected clinical measurements and medical history can help classify liver fibrosis screening outcomes.</p>
  </div>
  <div class="hg-about-meta">
    <div>Application version</div><strong>1.0</strong>
    <div style="margin-top:13px">Finalized model</div><strong>Tuned Logistic Regression</strong>
    <div style="margin-top:13px">Research dataset</div><strong>NHANES 2021–2023</strong>
  </div>
</section>

<div class="hg-about-grid">
  <section class="hg-about-card">
    <h2>Data source &amp; research objective</h2>
    <p><strong>National Health and Nutrition Examination Survey (NHANES)</strong>, August 2021–August 2023, published by the CDC's National Center for Health Statistics (NCHS).</p>
    <p>The cleaned analysis sample includes <strong>4,987 adults</strong> and 25 predictive features covering demographics, body measurements, laboratory biomarkers and medical history.</p>
    <p>The study-defined positive label is median liver stiffness (LUXSMED) greater than 8 kPa; it is a cross-sectional screening proxy rather than a confirmed diagnosis.</p>
    <a href="https://wwwn.cdc.gov/nchs/nhanes/search/DataPage.aspx?Component=Examination&amp;Cycle=2021-2023" target="_blank" rel="noopener noreferrer">CDC NHANES data documentation ↗</a>
  </section>

  <section class="hg-about-card">
    <h2>Machine learning methodology</h2>
    <ul>
      <li>Data cleaning and leakage-aware preprocessing pipeline.</li>
      <li>Stratified 80/20 split: 3,989 training and 998 held-out test records.</li>
      <li>Comparison of Logistic Regression, Decision Tree, Random Forest and XGBoost.</li>
      <li>Class-weighting experiments, grouped permutation importance and hyperparameter tuning with 5-fold stratified cross-validation.</li>
      <li>F2-based threshold optimization using out-of-fold training scores and held-out evaluation.</li>
    </ul>
  </section>

  <section class="hg-about-card">
    <h2>Application &amp; technology</h2>
    <p>HepatoGuard combines the trained preprocessing and classification pipeline with a guided 25-feature assessment, data-quality warnings, downloadable reports and an interactive model performance dashboard.</p>
    <div class="hg-about-tags">
      <span>Python</span><span>Streamlit</span><span>scikit-learn</span><span>pandas</span>
      <span>NumPy</span><span>Plotly</span><span>joblib</span><span>CSS</span>
    </div>
    <p style="margin-top:10px;margin-bottom:0">The local prototype uses session state rather than a configured patient database. Downloaded reports contain submitted measurements; avoid identifiable patient information.</p>
  </section>

  <section class="hg-about-card">
    <h2>Limitations &amp; responsible use</h2>
    <ul>
      <li>No independent external clinical validation or probability calibration.</li>
      <li>Cross-sectional classification; not a forecast of future disease onset.</li>
      <li>False-positive and false-negative classifications remain possible.</li>
      <li>Training-range and unit warnings are empirical safeguards, not clinical reference intervals.</li>
      <li>Findings describe the analysis sample, not national prevalence estimates or guaranteed performance in other populations.</li>
    </ul>
  </section>
</div>

<div class="hg-about-notice">
  <strong>Research &amp; Educational Notice:</strong> HepatoGuard is not a medical diagnostic device and does not replace professional medical assessment. Neither a positive nor a negative model classification confirms or excludes liver fibrosis.
</div>
""")


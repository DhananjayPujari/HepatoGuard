# HepatoGuard

**Silent Liver Fibrosis Risk Prediction Using Machine Learning**

HepatoGuard is an end-to-end data science and Streamlit portfolio project that explores the classification of liver fibrosis screening outcomes using routinely collected clinical measurements, demographic information and medical history.

> **Research and educational prototype only.** This application is not a clinical diagnostic tool, and a positive or negative screening classification neither confirms nor excludes liver fibrosis. Use fictional or anonymized demonstration inputs only. The model score is not a calibrated individual disease probability.

## Project overview

The project takes a structured machine learning workflow from public survey data preparation through model comparison, threshold optimization, evaluation and an interactive application. The final model is a tuned Logistic Regression pipeline using 25 original features and an F2-optimized decision threshold of **0.3863731935**.

### Application

| Page | Functionality |
|---|---|
| Home | Project overview, key metrics and application navigation |
| Risk Assessment | Six-step guided assessment, 25 inputs, BMI calculator, user-friendly dropdowns and data-quality warnings |
| Results | Screening classification, model score, decision threshold, input summary and downloadable HTML report |
| Model Performance | Held-out evaluation, ROC and PR curves, algorithm comparison, class weighting, threshold optimization, permutation importance and generalization analysis |
| About | Data source, methodology, technology stack and responsible-use limitations |

## Dataset and target

The source is the **National Health and Nutrition Examination Survey (NHANES), August 2021–August 2023**, published by CDC/NCHS.

- Cleaned analysis sample: 4,987 adult records.
- Negative labels: 4,392 (88.07%); positive labels: 595 (11.93%).
- Inputs: 25 original features spanning demographics, body measurements, liver biomarkers, metabolic and renal markers, complete blood count and medical/lifestyle history.
- Study-defined target: positive when the median liver stiffness measurement, LUXSMED, is greater than 8 kPa. This is a cross-sectional screening proxy, not a histologically confirmed diagnosis.
- Stratified 80/20 train/test split: 3,989 training records and 998 held-out records.

Source: [CDC NHANES examination data and documentation](https://wwwn.cdc.gov/nchs/nhanes/search/DataPage.aspx?Component=Examination&Cycle=2021-2023).

The application repository does not require raw participant records. The training range and curve JSON files contain aggregate evaluation information rather than individual records.

## Machine learning methodology

1. Data preparation, missing-value handling and exploratory analysis.
2. Stratified train/test split with the held-out set reserved for final evaluation.
3. Pipeline-based numerical median imputation and robust scaling, plus categorical one-hot encoding.
4. Comparison of Logistic Regression, Decision Tree, Random Forest and XGBoost with and without class weights.
5. Grouped permutation importance and comparison of 25-feature and 20-feature sets.
6. GridSearchCV for Logistic Regression and Decision Tree; RandomizedSearchCV for Random Forest and XGBoost, using stratified five-fold cross-validation.
7. F2-based threshold selection using pooled out-of-fold predictions on the training partition.
8. Model selection based on internal validation, comparable discrimination, small train–CV gaps and simplicity.
9. Final held-out evaluation and deployment of the selected pipeline.

## Model evaluation

### Tuned mean cross-validation scores (development data)

| Model | Precision | Recall | F1 | ROC-AUC | Average precision |
|---|---:|---:|---:|---:|---:|
| Logistic Regression | 0.3451 | 0.5736 | 0.4307 | 0.7943 | 0.4285 |
| Decision Tree | 0.4853 | 0.1702 | 0.2510 | 0.7230 | 0.3042 |
| Random Forest | 0.7108 | 0.0924 | 0.1622 | 0.7951 | 0.4276 |
| XGBoost | 0.5894 | 0.1954 | 0.2922 | 0.7963 | 0.4257 |

The tuned Logistic Regression had the smallest observed training–CV average precision gap (0.0165). Tuned CV metrics are internal development estimates and may be optimistic after model selection.

### Final held-out performance

| Metric | Logistic Regression |
|---|---:|
| Accuracy | 75.25% |
| Precision | 28.38% |
| Sensitivity / recall | 70.59% |
| Specificity | 75.88% |
| F1-score | 0.4048 |
| F2-score | 0.5440 |
| ROC-AUC | 0.7968 |
| Average precision | 0.4729 |

**Confusion matrix (998 records, optimized threshold)**

| Actual / predicted | Negative | Positive |
|---|---:|---:|
| Negative | 667 | 212 |
| Positive | 35 | 84 |

The model identified 84 of 119 positive screening labels. The all-negative baseline would attain 88.08% accuracy while detecting none of the positives, illustrating why accuracy alone is insufficient for this class-imbalanced problem.

## Technology stack

- Python 3.13.0
- Streamlit 1.68.0
- Scikit-learn 1.5.2
- pandas, NumPy, SciPy
- Plotly
- Joblib
- Custom CSS and HTML

## Repository structure

```text
HepatoGuard/
├── .streamlit/
│   └── config.toml
├── assets/
│   ├── home_hero.png
│   ├── performance_curves.json
│   └── training_ranges.json
├── pages/
│   ├── home.py
│   ├── risk_assessment.py
│   ├── results.py
│   ├── model_performance.py
│   └── about.py
├── app.py
├── HepatoGuard_Model.pkl
├── requirements.txt
├── .gitignore
└── README.md
```

The serialized artifact contains the fitted preprocessing and Logistic Regression pipeline, feature order and selected threshold. Keep it alongside its matching curve and range references. Only load pickle/Joblib artifacts from trusted sources.

## Run locally

Install Python 3.13 and open a terminal in the project directory.

### Windows PowerShell

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
python -m streamlit run app.py
```

### Linux / macOS

```bash
python3.13 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python -m streamlit run app.py
```

Open the local URL shown by Streamlit (typically `http://localhost:8501`). The included trained model is intended for inference; retraining is not necessary.

## Responsible use and limitations

- Research-only classification of a cross-sectional proxy, not diagnosis or prediction of future disease.
- No independent external clinical validation or probability calibration.
- False positives and false negatives remain possible, as shown by the test confusion matrix.
- Class weighting and F2 threshold selection emphasize recall, trading off precision and specificity.
- Training-range and possible unit-mismatch warnings are empirical safeguards, not clinically validated reference intervals.
- The results describe this analysis sample, not national prevalence estimates or guaranteed performance in other populations.
- The local prototype uses session state instead of a configured patient database. Downloaded reports contain the supplied measurements. Do not enter identifiable patient information, and do not commit reports or private data to Git.

## Deployment status

Version 1.0 has been tested locally. Cloud deployment and remote environment compatibility are pending final verification.

## Acknowledgement

NHANES data are provided by the National Center for Health Statistics (NCHS), Centers for Disease Control and Prevention (CDC). HepatoGuard is an independent portfolio project and is not affiliated with or endorsed by CDC/NCHS.

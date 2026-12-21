<div align="center">


<img src="docs/readme/hepatoguard-banner.svg" width="100%" alt="HepatoGuard"/>


[![Launch application](https://img.shields.io/badge/Launch_Application-1D4ED8?style=for-the-badge&logo=streamlit&logoColor=white)](https://hepatoguard.streamlit.app/)
[![Python](https://img.shields.io/badge/Python-3776AB?style=flat-square&logo=python&logoColor=white)](https://www.python.org/)
[![Scikit-learn](https://img.shields.io/badge/Scikit--learn-F7931E?style=flat-square&logo=scikitlearn&logoColor=white)](https://scikit-learn.org/)
[![Streamlit](https://img.shields.io/badge/Streamlit-FF4B4B?style=flat-square&logo=streamlit&logoColor=white)](https://streamlit.io/)

[Live Demo](https://hepatoguard.streamlit.app/) · [Dataset](#dataset-and-screening-target) · [Model Development](#machine-learning-workflow) · [Results](#final-held-out-evaluation) · [Run Locally](#run-locally)

**4,987 adult records · 25 input features · 4 algorithms evaluated**

</div>

> **Research and educational prototype only.** HepatoGuard classifies a study-defined screening outcome, not a clinical diagnosis or future disease risk. Neither a positive nor a negative result confirms or excludes liver fibrosis. Use fictional or anonymized demonstration inputs only; the model score is not a calibrated individual disease probability.

---

## Project Overview

HepatoGuard explores whether demographic information, routinely collected clinical measurements and medical history can help classify an elastography-based liver fibrosis screening outcome.

The project brings together data preparation, exploratory analysis, model development, validation and the deployment of a multipage Streamlit application.

### The analytical challenge

The dataset is imbalanced: fewer than 12% of retained records have a positive screening label. A model that always predicts the negative class could appear highly accurate while missing every positive case.

Rather than optimizing accuracy alone, the project compares discrimination, recall, precision, generalization and the effect of the classification threshold.

### The solution

- Four classification algorithms evaluated using stratified cross-validation.
- Algorithm-specific preprocessing and class-weight experiments.
- Feature-set comparison and hyperparameter tuning using average precision.
- Recall-oriented threshold optimization and final held-out evaluation.
- A guided assessment interface and a dedicated model performance dashboard.

---

## Dataset and Screening Target

[![Explore Dataset Documentation](https://img.shields.io/badge/Explore_Dataset_Documentation-0B2340?style=for-the-badge&logo=files&logoColor=white)](docs/dataset.md)

**Source:** National Health and Nutrition Examination Survey (NHANES), August 2021–August 2023, published by CDC/NCHS.

[Official NHANES examination data and documentation](https://wwwn.cdc.gov/nchs/nhanes/search/DataPage.aspx?Component=Examination&Cycle=2021-2023)

- **Analysis sample:** 4,987 adult records after cleaning.
- **Target:** `Liver_Fibrosis_Risk` — positive when median liver stiffness (LUXSMED) is greater than 8 kPa, otherwise negative. This is a cross-sectional, study-defined proxy, not a confirmed diagnosis.
- **Predictors:** 25 original input features spanning demographics, body measurements, liver biomarkers, metabolic and renal markers, complete blood count, and medical and lifestyle history.
- **Data partition:** 3,989 training records and 998 held-out test records (stratified 80/20 split).

<div align="center">
  <img src="docs/readme/class-distribution.png" alt="Class distribution: 4,392 negative screening labels and 595 positive screening labels" width="560">
  <p><em>88.07% negative screening labels versus 11.93% positive in the cleaned analysis sample.</em></p>
</div>

The application requires no raw participant-level records for inference. The included JSON files contain aggregate evaluation curves and training reference ranges.

---

## Machine Learning Workflow

[![Explore Jupyter Notebook](https://img.shields.io/badge/Explore_Jupyter_Notebook-0B2340?style=for-the-badge&logo=jupyter&logoColor=F37626)](notebooks/HepatoGuard_Portfolio.ipynb)

The complete development notebook documents data preparation, exploratory analysis, feature engineering, model comparison, hyperparameter tuning, threshold optimization and final held-out evaluation.

**Problem Definition → Data Preparation → EDA → Preprocessing → Model Comparison → Tuning → Validation → Deployment**

### Data preparation & exploratory analysis

- Removed the non-informative participant identifier (`SEQN`).
- Distinguished structural missing values from unknown and refused questionnaire responses; retained a separate unknown category.
- Excluded records missing either an entire biochemistry or complete blood count panel.
- Checked duplicate records, non-positive measurements and selected clinical consistency rules.
- Assessed outliers using boxplots and the IQR method; retained extreme measurements rather than automatically capping or deleting them.
- Explored feature distributions, skewness, correlations and observed differences between screening groups.

### Preprocessing & feature selection

- Reserved a stratified test set for final evaluation.
- Used median imputation for numerical inputs and one-hot encoding for categorical inputs.
- Applied RobustScaler for Logistic Regression inside the preprocessing pipeline; tree-based algorithms used unscaled numerical inputs.
- Compared class-weighted and unweighted model configurations.
- Used grouped permutation importance to compare the 25-feature set with a reduced 20-feature set; retained all 25 for tuning based on development results.

### Model development & tuning

| Algorithm | Search method | Precision | Recall | F1 | ROC-AUC | Average precision |
| :--- | :--- | ---: | ---: | ---: | ---: | ---: |
| Logistic Regression | GridSearchCV | 0.3451 | 0.5736 | 0.4307 | 0.7943 | 0.4285 |
| Decision Tree | GridSearchCV | 0.4853 | 0.1702 | 0.2510 | 0.7230 | 0.3042 |
| Random Forest | RandomizedSearchCV | 0.7108 | 0.0924 | 0.1622 | 0.7951 | 0.4276 |
| XGBoost | RandomizedSearchCV | 0.5894 | 0.1954 | 0.2922 | 0.7963 | 0.4257 |

*Mean stratified five-fold cross-validation results for tuned configurations at their default decision rule, before threshold optimization. Search refit criterion: average precision. These are internal development estimates and can be optimistic after model selection.*

---

## Why Logistic Regression?

The final algorithm was selected using internal validation, rather than simply choosing the model with the highest accuracy.

- **Competitive discrimination:** ROC-AUC of 0.7943 in development CV, close to Random Forest and XGBoost.
- **Highest tuned mean CV average precision:** 0.4285 among the four evaluated configurations, with only a small advantage over the other leading models.
- **Smaller observed generalization gap:** training–CV average precision gap of 0.0165, compared with 0.3924 for Random Forest.
- **Simplicity:** a more parsimonious classifier with an easier-to-inspect fitted model than the tree ensembles.

<details>
<summary><strong>View learning curves for the four tuned models</strong></summary>

<div align="center">
  <img src="docs/readme/learning-curves.png" alt="Learning curves for four tuned models showing training and validation average precision; Logistic Regression has the smallest observed gap" width="800">
</div>

</details>

The learning curves and training–validation comparison supported Logistic Regression as a reasonable candidate. They do not establish performance in an independent clinical population.

### Classification threshold optimization

The selected model uses `C = 0.01` and class weights of `{0: 1, 1: 5}`.

The classification threshold was selected by maximizing the F2-score on pooled out-of-fold predictions from the training partition. F2 prioritizes recall more strongly than precision.

- **Default threshold:** 0.50 → **Optimized threshold:** 0.3864
- **Development recall:** 57.35% → 73.53%
- **Development precision:** 34.47% → 26.46%
- **Development F2-score:** 0.5063 → 0.5423

The higher sensitivity comes at the cost of additional false positives. These pooled out-of-fold results are for internal threshold selection, not independent test performance.

---

## Final Held-Out Evaluation

<div align="center">

### 0.7968 ROC-AUC · 70.59% Recall · 75.88% Specificity

**Selected model: tuned Logistic Regression**  
**Test sample: 998 records | Optimized threshold: 0.3863731935**

<img src="docs/readme/test-confusion-matrix.png" alt="Held-out confusion matrix: 667 true negatives, 212 false positives, 35 false negatives, and 84 true positives" width="560">

</div>

**Additional test metrics:** Accuracy 75.25% · Precision 28.38% · F1 0.4048 · F2 0.5440 · Average precision 0.4729.

The model classified 84 of 119 positive screening labels correctly, missed 35 positive labels and produced 212 false positives. An always-negative classifier would achieve 88.08% accuracy on the same test set but have zero recall for the positive class.

Random Forest was also evaluated on the held-out data: it achieved ROC-AUC 0.7827, recall 68.91% and average precision 0.4460. The observed differences are small.

These results illustrate why the model should be treated as an exploratory screening-classification prototype, not a clinically validated screening tool.

---


## Application Showcase

[![Launch HepatoGuard](https://img.shields.io/badge/Launch_HepatoGuard-1D4ED8?style=for-the-badge&logo=streamlit&logoColor=white)](https://hepatoguard.streamlit.app/)

### Home — Application Overview

Explore the project objectives, key performance metrics and application navigation.

<div align="center">
  <img src="docs/screenshots/home.png" width="100%" alt="HepatoGuard Home Page"/>
</div>

<details>
<summary><strong>Risk Assessment — Guided Screening Interface</strong></summary>

A six-step assessment featuring 25 input variables, a BMI calculator, input guidance and data-quality warnings.

<img src="docs/screenshots/risk_assessment.png" width="100%" alt="Risk Assessment Page"/>

</details>

<details>
<summary><strong>Results — Screening Classification</strong></summary>

Screening classification, model score, decision threshold, input summary and downloadable assessment report.

<img src="docs/screenshots/result.png" width="100%" alt="Results Page"/>

</details>

<details>
<summary><strong>Model Performance — Technical Evaluation</strong></summary>

Detailed model evaluation, algorithm comparison, threshold optimization, feature importance and generalization analysis.

<img src="docs/screenshots/model_performance.png" width="100%" alt="Model Performance Page"/>

</details>

<details>
<summary><strong>About — Project Methodology</strong></summary>

Project background, dataset information, technology stack and responsible-use limitations.

<img src="docs/screenshots/about.png" width="100%" alt="About Page"/>

</details>

---

## Technology Stack

- **Data processing & analysis:** Python · pandas · NumPy · SciPy
- **Data visualization:** Matplotlib · Seaborn · Plotly
- **Machine learning:** Scikit-learn · XGBoost · Joblib
- **Application & deployment:** Streamlit · HTML · CSS

Development environment: Python 3.13.0, Scikit-learn 1.5.2. See `requirements.txt` for the application dependencies.

---


## Repository Structure

```text
HepatoGuard/
├── .devcontainer/
├── .streamlit/
│   └── config.toml
│
├── assets/
│   ├── home_hero.png
│   ├── performance_curves.json
│   └── training_ranges.json
│
├── docs/
│   ├── dataset.md
│   ├── readme/
│   │   ├── hepatoguard-banner.svg
│   │   ├── class-distribution.png
│   │   ├── learning-curves.png
│   │   └── test-confusion-matrix.png
│   └── screenshots/
│       ├── home.png
│       ├── risk-assessment.png
│       ├── results.png
│       ├── model-performance.png
│       └── about.png
│
├── notebooks/
│   └── HepatoGuard_Portfolio.ipynb
│
├── pages/
│   ├── home.py
│   ├── risk_assessment.py
│   ├── results.py
│   ├── model_performance.py
│   └── about.py
│
├── app.py
├── HepatoGuard_Model.pkl
├── requirements.txt
├── .gitignore
└── README.md
```

**Repository organization**

- `assets/` — Application visuals and aggregate model reference data.
- `docs/` — Dataset documentation, evaluation charts and application screenshots.
- `notebooks/` — Machine learning development and evaluation notebook.
- `pages/` — Individual Streamlit application modules.
- `app.py` — Main application entry point.
- `HepatoGuard_Model.pkl` — Trained model, preprocessing pipeline and deployment configuration.


The serialized deployment artifact contains the fitted preprocessing and Logistic Regression pipeline, feature order and selected threshold. Keep the artifact with its matching range and curve files. Only load pickle or Joblib artifacts from trusted sources.

---

## Run Locally

Clone the repository:

```bash
git clone https://github.com/DhananjayPujari/HepatoGuard.git
cd HepatoGuard
```

Install Python 3.13, create a virtual environment and activate it.

**Windows (PowerShell)**

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
```

**Linux / macOS**

```bash
python3.13 -m venv .venv
source .venv/bin/activate
```

Install the dependencies and start the application:

```bash
python -m pip install -r requirements.txt
python -m streamlit run app.py
```

Open the local URL shown by Streamlit (typically `http://localhost:8501`). The supplied trained model supports local inference without the raw training CSV. Reproducing model training requires the corresponding training notebook, analysis dataset and environment.

---

## Responsible Use & Limitations

- The target is an elastography-based, cross-sectional screening proxy, not a confirmed diagnosis or prediction of future disease.
- No independent external clinical validation or probability calibration has been performed.
- False-positive and false-negative classifications remain possible; the intentionally recall-oriented threshold trades off precision and specificity.
- Training-range and unit-mismatch warnings are empirical safeguards, not clinically validated reference intervals.
- Results describe this analysis sample, not national prevalence estimates or guaranteed performance in other populations.
- The prototype uses session state rather than a configured patient database. Reports contain supplied measurements. Do not enter identifiable patient information or commit private data or generated reports to Git.

**Future work:** investigate external validation, probability calibration, and the performance of a shorter feature set to reduce input burden.

---

## Acknowledgement

Data are provided by the National Center for Health Statistics (NCHS), Centers for Disease Control and Prevention (CDC), through NHANES. HepatoGuard is an independent portfolio project and is not affiliated with or endorsed by CDC/NCHS.

<div align="center">

**Developed by [Dhananjay Pujari](https://github.com/DhananjayPujari)**

[View Live Application](https://hepatoguard.streamlit.app/)

</div>

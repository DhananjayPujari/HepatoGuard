# HepatoGuard — Dataset Documentation

[Back to project README](../README.md) · [Development notebook](../notebooks/HepatoGuard_Portfolio.ipynb)

## Data source and scope

HepatoGuard uses a consolidated analysis CSV derived from the National Health and Nutrition Examination Survey (NHANES), August 2021–August 2023, published by CDC/NCHS. The source survey releases demographic, examination, laboratory and questionnaire components separately.

- [NHANES 2021–2023 data and codebooks](https://wwwn.cdc.gov/nchs/nhanes/ContinuousNhanes/default.aspx?Cycle=2021-2023)
- [Examination data and documentation](https://wwwn.cdc.gov/nchs/nhanes/search/DataPage.aspx?Component=Examination&Cycle=2021-2023)
- [Liver ultrasound transient elastography codebook (LUX_L)](https://wwwn.cdc.gov/Nchs/Data/Nhanes/Public/2021/DataFiles/LUX_L.htm)
- [NCHS Data User Agreement](https://www.cdc.gov/nchs/policy/data-user-agreement.html)

The fields below are the **consolidated project column names**, not the original NHANES variable identifiers. The exact source-file joins, field mapping and initial cohort construction were not archived in the repository and cannot be reconstructed with certainty from the model notebook alone.

## Analysis cohort

| Stage | Records | Columns |
| :--- | ---: | ---: |
| Consolidated input CSV | 5,526 | 27 |
| After dropping the participant identifier and excluding incomplete laboratory panels | 4,987 | 26 |
| Model inputs | 4,987 | 25 predictors + 1 target |

A total of 539 records were excluded because at least one entire required laboratory panel was unavailable: 474 negative and 65 positive screening labels. The retained dataset contains no duplicate records according to the original notebook's duplicate check.

### Class distribution and split

| Partition | Negative | Positive | Total |
| :--- | ---: | ---: | ---: |
| Full analysis sample | 4,392 | 595 | 4,987 |
| Training (80%) | 3,513 | 476 | 3,989 |
| Held-out test (20%) | 879 | 119 | 998 |

Positive labels represent 11.93% of the retained analysis sample. This is a sample-specific proportion, not a population prevalence estimate.

The original notebook used a stratified split with `test_size=0.20` and `random_state=42`. The held-out test set was reserved from model fitting, hyperparameter tuning and threshold selection.

<div align="center">
  <img src="readme/class-distribution.png" width="560" alt="4,392 negative and 595 positive screening labels">
</div>

## Target definition

| Project column | Type | Description |
| :--- | :--- | :--- |
| `Liver_Fibrosis_Risk` | Binary | Study-defined screening proxy based on median liver stiffness (NHANES `LUXSMED`) |

According to the project's dataset definition, labels are assigned as follows:

- **Yes / 1:** median liver stiffness greater than 8 kPa.
- **No / 0:** median liver stiffness at or below 8 kPa.

The threshold is a project-specific labeling convention, not a universal diagnostic cutoff. It must not be confused with the model's separately optimized classification-score threshold (approximately 0.3864).

The target reflects a cross-sectional measurement rather than a confirmed clinical diagnosis or prediction of future disease. The exact original elastography eligibility and missing-target filters were not documented in the files provided for this guide.

## Predictor data dictionary

The model uses 19 numerical predictors and six coded categorical predictors. The input feature names and units below were checked against the original model-development notebook.

### Demographic and anthropometric features

| Feature | Description | Unit / coding |
| :--- | :--- | :--- |
| `Age_years` | Age | Years |
| `Sex_code` | Recorded sex | 1 = Male; 2 = Female |
| `BMI_kg_m2` | Body mass index | kg/m² |
| `Waist_cm` | Waist circumference | cm |

### Liver-associated laboratory measurements

| Feature | Description | Unit |
| :--- | :--- | :--- |
| `ALT_U_L` | Alanine aminotransferase | U/L |
| `AST_U_L` | Aspartate aminotransferase | U/L |
| `ALP_U_L` | Alkaline phosphatase | U/L |
| `GGT_U_L` | Gamma-glutamyl transferase | U/L |
| `Albumin_g_dL` | Albumin | g/dL |
| `Bilirubin_mg_dL` | Bilirubin | mg/dL |
| `Total_Protein_g_dL` | Total protein | g/dL |

### Metabolic and renal measurements

| Feature | Description | Unit |
| :--- | :--- | :--- |
| `Creatinine_mg_dL` | Creatinine | mg/dL |
| `Total_Cholesterol_mg_dL` | Total cholesterol | mg/dL |
| `Triglycerides_mg_dL` | Triglycerides | mg/dL |
| `Glucose_mg_dL` | Glucose | mg/dL |
| `HbA1c_pct` | Hemoglobin A1c | % |
| `HDL_mg_dL` | High-density lipoprotein cholesterol | mg/dL |

### Complete blood count measurements

| Feature | Description | Unit |
| :--- | :--- | :--- |
| `Platelets_1000_uL` | Platelet count | 1,000 cells/µL |
| `WBC_1000_uL` | White blood cell count | 1,000 cells/µL |
| `Hemoglobin_g_dL` | Hemoglobin | g/dL |

### Medical and lifestyle history

| Feature | Description | Project coding after cleaning |
| :--- | :--- | :--- |
| `Diabetes_History_code` | Reported diabetes history | 1 = Yes; 2 = No; 3 = Borderline; -1 = Unknown |
| `Hypertension_History_code` | Reported hypertension history | 1 = Yes; 2 = No; -1 = Unknown |
| `Ever_Alcohol_code` | Reported lifetime alcohol history | 1 = Yes; 2 = No; -1 = Unknown |
| `Alcohol_Frequency_code` | Reported frequency of alcohol consumption in the past year | See code map below |
| `Ever_100_Cigarettes_code` | Reported lifetime smoking of at least 100 cigarettes | 1 = Yes; 2 = No; -1 = Unknown |

<details>
<summary><strong>Alcohol-frequency code map used in the project</strong></summary>

| Code | Meaning |
| ---: | :--- |
| -1 | Unknown |
| 0 | None in past year |
| 1 | Every day |
| 2 | Nearly every day |
| 3 | 3–4 times/week |
| 4 | 2 times/week |
| 5 | Once/week |
| 6 | 2–3 times/month |
| 7 | Once/month |
| 8 | 7–11 times/year |
| 9 | 3–6 times/year |
| 10 | 1–2 times/year |

</details>

The coding reflects the project's notebook, including the recoded unknown category (-1). It is not intended as a substitute for the original NHANES questionnaire instruments or codebooks.

## Preprocessing and data quality

- Dropped `SEQN`, the respondent identifier, from the model inputs.
- Distinguished structural missingness in alcohol responses from unknown/refused responses and corrected near-zero conversion artifacts.
- Represented unknown/refused categorical responses using the designated unknown category where implemented.
- Removed records lacking either an entire biochemistry or complete blood count panel.
- Checked duplicates, non-positive numerical values and selected clinical consistency rules.
- Retained extreme measurements rather than automatically treating IQR outliers as invalid.
- Learned numerical median imputation from training data; used categorical one-hot encoding, and robust scaling inside the selected Logistic Regression model's preprocessing pipeline.
- Kept all 25 predictors following grouped permutation importance and feature-set comparison.

The application accepts clinical measurements in their original display units. Scaling is internal to the fitted Logistic Regression pipeline.

## Data access and reproducibility

The deployed application includes a trained model and aggregate reference data. It does **not** require the training CSV for inference.

The published notebook preserves the historical development results. To attempt training reproduction:

1. Retrieve the original NHANES source components and applicable codebooks from the links above.
2. Obtain the matching consolidated analysis CSV named `NHANES_2021_2023.csv`, or reconstruct it using the original verified extraction and cohort-building workflow.
3. Place the CSV in the notebook's working directory or set `DATA_PATH` accordingly.
4. Use the recorded development environment and execute the [development notebook](../notebooks/HepatoGuard_Portfolio.ipynb) sequentially.

The matching consolidated CSV and its initial construction script are not included in this repository. Consequently, **exact independent retraining from the public source files alone is not currently guaranteed**. This guide documents the verified schema and downstream transformations, rather than claiming an unverified source-to-CSV pipeline.

For portfolio publication, the original participant-level CSV is intentionally not included. Follow the NCHS Data User Agreement and review any proposed data redistribution or use. Do not attempt re-identification or publish identifiable information.

## Study limitations

- The data and target are cross-sectional. The outcome is a screening proxy, not a diagnosis.
- Selection and missing-data rules may affect the composition of the analysis cohort.
- The analysis does not establish population prevalence or external clinical performance.
- Model scores are not calibrated individual disease probabilities; external validation and calibration remain future work.
- Application demonstration inputs should be fictional or anonymized.

HepatoGuard is an independent educational portfolio prototype. It is not affiliated with or endorsed by CDC/NCHS.

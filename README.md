# 🌸 PCOS Clinical Decision Support System

An AI-assisted clinical decision support prototype designed to support earlier PCOS recognition, phenotype classification and more equitable diagnostic practices.

## Overview

Polycystic Ovary Syndrome (PCOS) can be challenging to diagnose due to variations in clinical presentation and differences in how symptoms are recognised across patient populations. Diagnostic delays can result in missed opportunities for early intervention.

This project aims to address these challenges through an integrated application that combines machine learning, clinical decision-support logic and AI-generated insights to help identify potential diagnostic patterns and underdiagnosis risks.

## Key Features

### 1. Phenotype Router
- Uses a trained Random Forest model to estimate PCOS probability.
- Evaluates patient profiles against Rotterdam diagnostic criteria.
- Classifies PCOS phenotypes (A–D).
- Generates phenotype-specific care pathways, differential diagnoses and monitoring recommendations.
- Highlights missing investigations that may improve prediction confidence.
- Provides feature importance visualisations.
- Includes an adolescent-specific diagnostic pathway.
- Generates AI-assisted clinical commentary using Claude.

### 2. Diagnostic Audit
- Records and analyses multiple patient visits.
- Tracks changes in Rotterdam criteria across visits.
- Identifies potential missed diagnostic opportunities.
- Visualises diagnostic progression through a visit timeline.
- Generates AI-assisted audit commentary.
- Supports JSON export of audit results.

### 3. Diagnostic Disparity Alerts
- Evaluates potential underdiagnosis risk based on patient profiles.
- Considers factors such as age, BMI, ethnicity, insurance status and previous visits.
- Highlights potential barriers and risk factors associated with diagnostic disparities.
- Provides contextual alerts to encourage further clinical investigation.

### 4. Clinical AI Assistant
- Provides conversational support on PCOS diagnostic criteria and disparities.
- Explains potential diagnostic biases and underdiagnosis patterns.
- Uses Anthropic's Claude API to generate responses.

## Technical Architecture

The application combines machine learning predictions with rule-based clinical routing and AI-generated commentary.

- **Machine Learning:** Random Forest classifier for PCOS probability estimation.
- **Clinical Logic:** Rotterdam criteria evaluation, phenotype classification and diagnostic routing.
- **Equity Analysis:** Rule-based checks for potential underdiagnosis risks.
- **Generative AI:** Anthropic Claude API for clinical commentary and conversational assistance.
- **Interface:** Streamlit application.

## Technologies Used

- Python
- Streamlit
- Scikit-learn
- Pandas
- NumPy
- Anthropic API

## Project Structure

```text
pcos_app_fixed/
│
├── app.py
├── model.py
├── router.py
├── validate.py
├── requirements.txt
├── .gitignore
│
├── data/
│   └── pcos_labelled.csv
│
├── models/
│   └── pcos_rf_model.pkl
│
└── utils/
    ├── __init__.py
    ├── audit.py
    ├── check_equity.py
    ├── equity.py
    └── predict.py
```

## Getting Started

### Prerequisites

- Python
- pip
- An Anthropic API key for AI-powered features

### 1. Clone the repository

```bash
git clone https://github.com/gr33shma/Bioficient-BioHackathon-2026-.git
cd Bioficient-BioHackathon-2026-/pcos_app_fixed
```

*Adjust the directory path if the project files are stored at the repository root.*

### 2. Install dependencies

```bash
pip install -r requirements.txt
```

### 3. Configure the Anthropic API key

Set your API key as an environment variable.

On macOS/Linux:

```bash
export ANTHROPIC_API_KEY="your-api-key"
```

On Windows PowerShell:

```powershell
$env:ANTHROPIC_API_KEY="your-api-key"
```

### 4. Run the application

```bash
streamlit run app.py
```

The application should open in your browser.

## Model Validation

The project includes a validation script (`validate.py`) to evaluate prediction performance and test diagnostic routing and equity-related logic.

Results from a local validation run:

| Metric | Result |
|---|---:|
| True Positives | 168 |
| True Negatives | 298 |
| False Positives | 66 |
| False Negatives | 8 |
| Recall | 95.5% |
| Precision | 71.8% |
| F1 Score | 0.820 |

The validation suite also tests equity flags, adolescent diagnostic routing, negative PCOS predictions and handling of missing investigations.

These are internal prototype validation results and should not be interpreted as evidence of clinical performance or generalisability.

To run the validation suite:

```bash
python validate.py
```

## Disclaimer

This application is an experimental clinical decision-support prototype developed for research and educational purposes.

It is not intended to replace professional medical judgement, provide definitive diagnoses or prescribe treatment. Its predictions and recommendations have not been established as clinically validated. All outputs require independent clinical assessment.

The included dataset is synthetic and does not contain real patient records. Users should not enter identifiable patient information into the application without appropriate privacy safeguards and authorisation.

---

Developed as part of the Bioficient BioHackathon 2026.
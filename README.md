# Banking Fraud Analytics ETL

> An end-to-end analytics application that combines ETL, rule-based checks, anomaly detection, and a Flask dashboard for banking fraud investigation.

[![Python](https://img.shields.io/badge/Python-3.x-3776AB?logo=python&logoColor=white)](https://www.python.org/)
[![Flask](https://img.shields.io/badge/Flask-Web%20App-000000?logo=flask&logoColor=white)](https://flask.palletsprojects.com/)
[![Machine Learning](https://img.shields.io/badge/ML-Isolation%20Forest-F7931E?logo=scikitlearn&logoColor=white)](https://scikit-learn.org/)
[![Data](https://img.shields.io/badge/Data-ETL%20%7C%20SQLite-0F766E)](https://github.com/gopika-13-S/Bank-analytics-ETL)

## Overview

Banking Fraud Analytics ETL demonstrates how transaction data can move from generation and cleaning to storage, fraud scoring, and investigation. The application combines deterministic rules with the Isolation Forest algorithm and presents risk categories through an interactive Flask dashboard.

The project is built with synthetic banking data for educational and portfolio use.

## Key features

- Generate synthetic customer and transaction data
- Clean, transform, and enrich data through an ETL workflow
- Store processed data in a SQLite warehouse
- Detect suspicious activity with rule-based logic
- Identify anomalies with Isolation Forest
- Categorize transactions by risk level
- Explore results through a Flask dashboard and charts
- Generate optional AI-assisted and voice summaries when configured

## Workflow

```text
Generate sample data → ETL cleaning and enrichment → SQLite warehouse
                                                        ↓
                                  Rules + Isolation Forest anomaly scoring
                                                        ↓
                                          Flask monitoring dashboard
```

## Tech stack

- Python
- Flask
- Pandas and NumPy
- Scikit-learn Isolation Forest
- SQLite
- Chart.js, HTML, CSS, and JavaScript
- Optional Ollama and pyttsx3 integrations

## Run locally

```bash
git clone https://github.com/gopika-13-S/Bank-analytics-ETL.git
cd Bank-analytics-ETL
python -m venv .venv
source .venv/bin/activate       # Windows: .venv\\Scripts\\activate
pip install -r requirements.txt
```

Run the pipeline from the `digital banking` directory:

```bash
cd "digital banking"
python generate_data.py
python etl_pipeline.py
python warehouse.py
python fraud_detection.py
python app.py
```

Open `http://127.0.0.1:5000` in your browser.

## Project structure

```text
Bank-analytics-ETL/
├── digital banking/
│   ├── app.py
│   ├── generate_data.py
│   ├── etl_pipeline.py
│   ├── warehouse.py
│   ├── fraud_detection.py
│   └── ai_fraud_report.py
├── digital banking/data/
└── requirements.txt
```

## Production considerations

This project uses synthetic data and is not a production fraud platform. A production implementation would require secure data handling, model monitoring, access controls, audit logging, explainability, and validation against approved financial-risk policies.

## Author

**Gopika S** · [GitHub](https://github.com/gopika-13-S)

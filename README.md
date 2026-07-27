# Bank-Analytics-ETL
# 🛡️ Banking Fraud Detection System

## Overview

This project is an End-to-End AI-Powered Banking Fraud Detection System developed using Python, Flask, SQLite, Machine Learning, and ETL pipelines. It detects suspicious banking transactions using rule-based logic and the Isolation Forest algorithm and displays the results through an interactive dashboard with AI-generated fraud analysis.

---

## Features

- End-to-end ETL pipeline
- Banking transaction data processing
- SQLite data warehouse
- Rule-based fraud detection
- Machine Learning fraud detection (Isolation Forest)
- Risk classification (High, Medium, Low)
- Interactive Flask dashboard
- AI-powered fraud analysis using Ollama
- Voice summary using pyttsx3

---

## Tech Stack

- Python
- Flask
- SQLite
- Pandas
- Scikit-learn
- Ollama (Llama 3.2)
- pyttsx3
- HTML
- CSS
- JavaScript
- Chart.js

---

## Project Structure

```
Banking-Fraud-Detection-System/
│
├── app.py
├── generate_data.py
├── etl_pipeline.py
├── warehouse.py
├── fraud_detection.py
├── requirements.txt
├── README.md
│
└── data/
    ├── banking_warehouse.db
    ├── customers.csv
    ├── transactions.csv
    └── enriched_transactions.csv
```

---

## Workflow

```
Generate Data
      ↓
ETL Pipeline
      ↓
SQLite Data Warehouse
      ↓
Fraud Detection
      ↓
Flask Dashboard
      ↓
AI Fraud Analysis
```

---

## Installation

```bash
git clone https://github.com/yourusername/Banking-Fraud-Detection-System.git

cd Banking-Fraud-Detection-System

pip install -r requirements.txt
```

---

## Run the Project

```bash
python generate_data.py

python etl_pipeline.py

python warehouse.py

python fraud_detection.py

python app.py
```

Open:

```
http://127.0.0.1:5000
```

---

## Screenshots

### Landing Page
(Add screenshot here)

### Dashboard
(Add screenshot here)

### AI Fraud Analysis
(Add screenshot here)

---

## Future Improvements

- Real-time transaction monitoring
- User authentication
- Cloud database integration
- REST API support
- Docker deployment

---

## Author

**Gopika S**

Bachelor of Engineering (Computer Science & Engineering)

Interested in Python, Machine Learning, Artificial Intelligence, Data Engineering, and Software Development.

---

## License

This project is created for educational and portfolio purposes.

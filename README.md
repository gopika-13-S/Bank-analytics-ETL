# 🛡️ Banking Fraud Detection System

## 📌 Overview
This project is an End-to-End AI-Powered Banking Fraud Detection System developed using Python, Flask, SQLite, Machine Learning, and ETL pipelines. It analyzes banking transactions, detects potentially fraudulent activities using rule-based logic and the Isolation Forest algorithm, and presents the results through an interactive web dashboard with AI-generated fraud insights.

---

## 🚀 Features
- 🔹 Synthetic banking data generation
- 🔹 ETL pipeline for data cleaning and transformation
- 🔹 SQLite data warehouse
- 🔹 Rule-based fraud detection
- 🔹 Machine Learning fraud detection using Isolation Forest
- 🔹 Real-time fraud monitoring dashboard
- 🔹 Risk categorization (High, Medium, Low)
- 🔹 AI-powered fraud analysis using Ollama (Llama 3.2)
- 🔹 Voice summary using pyttsx3
- 🔹 Interactive charts and transaction details

---

## 🛠️ Tech Stack

### Programming Language
- Python

### Framework
- Flask

### Database
- SQLite

### Machine Learning
- Scikit-learn (Isolation Forest)

### Libraries
- Pandas
- Faker
- pyttsx3
- Ollama

### Frontend
- HTML
- CSS
- JavaScript
- Chart.js

---

## 📂 Project Structure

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

## ⚙️ Workflow

```
Generate Data
      │
      ▼
ETL Pipeline
      │
      ▼
SQLite Data Warehouse
      │
      ▼
Fraud Detection
      │
      ▼
Flask Dashboard
      │
      ▼
AI Analysis & Voice Report
```

---

## ▶️ Installation

Clone the repository

```bash
git clone https://github.com/yourusername/Banking-Fraud-Detection-System.git
```

Go to the project folder

```bash
cd Banking-Fraud-Detection-System
```

Install dependencies

```bash
pip install -r requirements.txt
```

---

## ▶️ Run the Project

Generate sample data

```bash
python generate_data.py
```

Run the ETL pipeline

```bash
python etl_pipeline.py
```

Create the data warehouse

```bash
python warehouse.py
```

Run fraud detection

```bash
python fraud_detection.py
```

Start the Flask application

```bash
python app.py
```

Open your browser and visit

```
http://127.0.0.1:5000
```

---

## 📊 Dashboard Highlights

- Transaction overview
- Fraud detection summary
- Risk distribution chart
- Transaction filtering
- Detailed transaction view
- AI-generated fraud analysis
- Voice-enabled fraud report

---

## 🎯 Future Enhancements

- Live transaction streaming
- Deep Learning-based fraud detection
- User authentication
- Cloud database integration
- Docker deployment
- REST API support

---

## 👩‍💻 Author

**Gopika S**

Bachelor of Engineering (Computer Science & Engineering)

Interested in Python, Machine Learning, AI, Data Engineering, and Software Development.

---

## 📄 License

This project is created for educational and portfolio purposes.

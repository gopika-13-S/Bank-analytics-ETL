import sqlite3
import pandas as pd
import pyttsx3
import ollama

# Load flagged transactions
conn = sqlite3.connect("data/banking_warehouse.db")
fraud_df = pd.read_sql(
    "SELECT * FROM fact_transactions WHERE is_fraud = 1 LIMIT 5", conn
)
conn.close()

# Prepare summary
fraud_summary = fraud_df[["transaction_id","amount","type","risk_flag"]].to_string(index=False)

# Free AI explanation using Ollama
print("=== Generating AI Analysis ===")
response = ollama.chat(
    model="llama3.2",
    messages=[{
        "role": "user",
        "content": f"""You are a banking fraud analyst.
Analyze these flagged transactions and explain in 3-4 sentences why they look suspicious.
Keep it simple and professional.

Transactions:
{fraud_summary}"""
    }]
)

ai_explanation = response["message"]["content"]
print(ai_explanation)

# Voice report
print("\n=== Speaking Report ===")
engine = pyttsx3.init()
engine.setProperty("rate", 150)
voice_text = f"Fraud Detection Report. {len(fraud_df)} suspicious transactions detected. {ai_explanation}"
engine.say(voice_text)
engine.runAndWait()
print("Voice report complete.")
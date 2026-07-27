import sqlite3
import pandas as pd
from sklearn.ensemble import IsolationForest

conn = sqlite3.connect("data/banking_warehouse.db")
df = pd.read_sql("SELECT * FROM fact_transactions", conn)

# Rule-based fraud detection
df["fraud_rule"] = (
    (df["amount"] > 40000) |
    (df["type"] == "debit") & (df["amount"] > 30000)
).astype(int)

# ML-based fraud detection (Isolation Forest)
features = df[["amount"]].copy()
model = IsolationForest(contamination=0.05, random_state=42)
df["fraud_ml"] = model.fit_predict(features)
df["fraud_ml"] = (df["fraud_ml"] == -1).astype(int)

# Combined fraud flag
df["is_fraud"] = ((df["fraud_rule"] == 1) | (df["fraud_ml"] == 1)).astype(int)

# Save results back to warehouse
df.to_sql("fact_transactions", conn, if_exists="replace", index=False)

print(f"Total transactions: {len(df)}")
print(f"Rule-based fraud: {df['fraud_rule'].sum()}")
print(f"ML-based fraud: {df['fraud_ml'].sum()}")
print(f"Total flagged: {df['is_fraud'].sum()}")
print("\nFraud samples:")
print(df[df["is_fraud"]==1][["transaction_id","amount","type","risk_flag"]].head(5))

conn.close()
print("\nFraud detection complete.")
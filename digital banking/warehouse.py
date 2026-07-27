import sqlite3
import pandas as pd

df = pd.read_csv("data/enriched_transactions.csv")

conn = sqlite3.connect("data/banking_warehouse.db")
cursor = conn.cursor()

cursor.executescript("""
CREATE TABLE IF NOT EXISTS dim_customer (
    customer_id TEXT PRIMARY KEY,
    name TEXT,
    email TEXT,
    phone TEXT,
    city TEXT,
    account_type TEXT
);

CREATE TABLE IF NOT EXISTS fact_transactions (
    transaction_id TEXT PRIMARY KEY,
    customer_id TEXT,
    amount REAL,
    type TEXT,
    timestamp TEXT,
    merchant TEXT,
    status TEXT,
    risk_flag TEXT,
    FOREIGN KEY (customer_id) REFERENCES dim_customer(customer_id)
);
""")

customers = df[["customer_id","name","email","phone","city","account_type"]].drop_duplicates()
customers.to_sql("dim_customer", conn, if_exists="replace", index=False)

transactions = df[["transaction_id","customer_id","amount","type","timestamp","merchant","status","risk_flag"]]
transactions.to_sql("fact_transactions", conn, if_exists="replace", index=False)

print(f"Warehouse loaded: {len(customers)} customers, {len(transactions)} transactions")

cursor.execute("SELECT risk_flag, COUNT(*), ROUND(AVG(amount),2) FROM fact_transactions GROUP BY risk_flag")
print("\nRisk Summary:")
for row in cursor.fetchall():
    print(f"  {row[0]}: {row[1]} transactions, avg amount: {row[2]}")

conn.close()
print("\nWarehouse saved to data/banking_warehouse.db")
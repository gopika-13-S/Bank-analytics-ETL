import pandas as pd
import os

# Read raw data
customers = pd.read_csv("data/customers.csv")
transactions = pd.read_csv("data/transactions.csv")

print(f"Customers loaded: {len(customers)}")
print(f"Transactions loaded: {len(transactions)}")

# Clean transactions
transactions["amount"] = transactions["amount"].round(2)
transactions["timestamp"] = pd.to_datetime(transactions["timestamp"])
transactions_clean = transactions[transactions["status"] == "success"].drop_duplicates(subset=["transaction_id"])

print(f"Clean transactions: {len(transactions_clean)}")

# Join with customers
enriched = transactions_clean.merge(customers, on="customer_id", how="left")

# Add risk flag
def risk_flag(amount):
    if amount > 10000:
        return "HIGH"
    elif amount > 5000:
        return "MEDIUM"
    else:
        return "LOW"

enriched["risk_flag"] = enriched["amount"].apply(risk_flag)

# Save output
os.makedirs("data", exist_ok=True)
enriched.to_csv("data/enriched_transactions.csv", index=False)

print(f"ETL complete. Rows processed: {len(enriched)}")
print("Saved to data/enriched_transactions.csv")
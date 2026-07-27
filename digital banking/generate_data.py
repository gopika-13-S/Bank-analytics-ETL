import random
from datetime import datetime, timedelta
from faker import Faker
import csv
import os

fake = Faker()
random.seed(42)

def generate_customers(n=100):
    customers = []
    for i in range(1, n+1):
        customers.append({
            "customer_id": f"CUST{i:04d}",
            "name": fake.name(),
            "email": fake.email(),
            "phone": fake.phone_number(),
            "city": fake.city(),
            "account_type": random.choice(["savings", "current", "salary"])
        })
    return customers

def generate_transactions(customers, n=1000):
    transactions = []
    start_date = datetime(2024, 1, 1)
    for i in range(1, n+1):
        customer = random.choice(customers)
        amount = round(random.uniform(10, 50000), 2)
        transactions.append({
            "transaction_id": f"TXN{i:06d}",
            "customer_id": customer["customer_id"],
            "amount": amount,
            "type": random.choice(["credit", "debit"]),
            "timestamp": (start_date + timedelta(
                days=random.randint(0, 365),
                hours=random.randint(0, 23),
                minutes=random.randint(0, 59)
            )).strftime("%Y-%m-%d %H:%M:%S"),
            "merchant": fake.company(),
            "status": random.choice(["success", "failed", "pending"])
        })
    return transactions

def save_csv(data, filename):
    os.makedirs("data", exist_ok=True)
    filepath = f"data/{filename}"
    with open(filepath, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=data[0].keys())
        writer.writeheader()
        writer.writerows(data)
    print(f"Saved {len(data)} records to {filepath}")

if __name__ == "__main__":
    customers = generate_customers(100)
    transactions = generate_transactions(customers, 1000)
    save_csv(customers, "customers.csv")
    save_csv(transactions, "transactions.csv")
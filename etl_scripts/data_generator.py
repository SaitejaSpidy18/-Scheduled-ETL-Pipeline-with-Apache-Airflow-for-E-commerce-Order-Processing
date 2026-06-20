import csv
import os
import random
from datetime import datetime, timedelta

OUTPUT_DIR = os.path.join(os.path.dirname(os.path.dirname(__file__)), "data", "raw_orders")
os.makedirs(OUTPUT_DIR, exist_ok=True)

PRODUCTS = ["Laptop", "Phone", "Keyboard", "Mouse", "Monitor", "Headphones"]

def generate_record(day_index, row_index):
    base_date = datetime.utcnow() - timedelta(days=(5 - day_index))
    order_id = f"ORD-{day_index:02d}-{row_index:03d}"
    record = {
        "order_id": order_id,
        "customer_id": f"CUST-{random.randint(100, 999)}",
        "product_name": random.choice(PRODUCTS),
        "item_price": round(random.uniform(10, 500), 2),
        "quantity": random.randint(1, 5),
        "order_date": base_date.strftime("%Y-%m-%d %H:%M:%S")
    }

    if row_index == 2:
        record["item_price"] = -25.50
    elif row_index == 4:
        record["order_id"] = ""
    elif row_index == 6:
        record["quantity"] = 0
    elif row_index == 8:
        record["order_date"] = "bad-date"

    return record

def main():
    for day in range(1, 6):
        file_name = f"orders_2023100{day}.csv"
        file_path = os.path.join(OUTPUT_DIR, file_name)

        with open(file_path, "w", newline="", encoding="utf-8") as csvfile:
            fieldnames = ["order_id", "customer_id", "product_name", "item_price", "quantity", "order_date"]
            writer = csv.DictWriter(csvfile, fieldnames=fieldnames)
            writer.writeheader()

            for row_num in range(1, 11):
                writer.writerow(generate_record(day, row_num))

        print(f"Generated {file_path}")

if __name__ == "__main__":
    main()

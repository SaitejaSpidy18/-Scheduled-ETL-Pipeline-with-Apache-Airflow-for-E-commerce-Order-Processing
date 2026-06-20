import pandas as pd
from etl_scripts.data_validation import validate_order_row, split_valid_invalid

def test_validate_order_row_valid():
    row = {
        "order_id": "ORD-001",
        "item_price": 100,
        "quantity": 2,
        "order_date": "2023-10-01 10:00:00"
    }
    errors = validate_order_row(row, set())
    assert errors == []

def test_validate_order_row_invalid():
    row = {
        "order_id": "",
        "item_price": -5,
        "quantity": 0,
        "order_date": "bad-date"
    }
    errors = validate_order_row(row, set())
    assert "Missing order_id" in errors
    assert "Non-positive item_price" in errors
    assert "Non-positive quantity" in errors
    assert "Invalid order_date" in errors

def test_split_valid_invalid():
    df = pd.DataFrame([
        {"order_id": "ORD-1", "customer_id": "C1", "product_name": "Laptop", "item_price": 100, "quantity": 1, "order_date": "2023-10-01 10:00:00"},
        {"order_id": "", "customer_id": "C2", "product_name": "Mouse", "item_price": -10, "quantity": 0, "order_date": "bad"}
    ])
    valid_df, invalid_df = split_valid_invalid(df)
    assert len(valid_df) == 1
    assert len(invalid_df) == 1

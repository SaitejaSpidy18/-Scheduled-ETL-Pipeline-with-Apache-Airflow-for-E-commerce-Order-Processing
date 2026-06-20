import pandas as pd
from etl_scripts.transform_logic import calculate_total_order_value, prepare_fact_orders

def test_calculate_total_order_value():
    df = pd.DataFrame([
        {
            "order_id": "ORD-1",
            "customer_id": "C1",
            "product_name": "Laptop",
            "item_price": 100.0,
            "quantity": 2,
            "order_date": "2023-10-01 10:00:00"
        }
    ])
    result = calculate_total_order_value(df)
    assert result.loc[0, "total_order_value"] == 200.0

def test_prepare_fact_orders():
    df = pd.DataFrame([
        {
            "order_id": "ORD-1",
            "customer_id": "C1",
            "product_name": "Laptop",
            "item_price": 100.0,
            "quantity": 2,
            "order_date": "2023-10-01 10:00:00"
        }
    ])
    result = prepare_fact_orders(df)
    assert "total_order_value" in result.columns
    assert len(result.columns) == 5

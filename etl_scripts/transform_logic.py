import pandas as pd

def calculate_total_order_value(df):
    working_df = df.copy()
    working_df["item_price"] = pd.to_numeric(working_df["item_price"], errors="coerce")
    working_df["quantity"] = pd.to_numeric(working_df["quantity"], errors="coerce")
    working_df["order_date"] = pd.to_datetime(working_df["order_date"], errors="coerce")
    working_df["total_order_value"] = working_df["item_price"] * working_df["quantity"]
    return working_df

def prepare_fact_orders(df):
    transformed_df = calculate_total_order_value(df)
    return transformed_df[
        ["order_id", "customer_id", "product_name", "total_order_value", "order_date"]
    ].copy()

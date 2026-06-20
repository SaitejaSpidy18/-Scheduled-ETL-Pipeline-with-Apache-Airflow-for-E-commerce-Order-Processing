import pandas as pd

def validate_order_row(row, seen_order_ids):
    errors = []

    order_id = row.get("order_id")
    if pd.isna(order_id) or str(order_id).strip() == "":
        errors.append("Missing order_id")
    else:
        if order_id in seen_order_ids:
            errors.append("Duplicate order_id in batch")
        seen_order_ids.add(order_id)

    try:
        item_price = float(row.get("item_price"))
        if item_price <= 0:
            errors.append("Non-positive item_price")
    except (TypeError, ValueError):
        errors.append("Invalid item_price")

    try:
        quantity = int(row.get("quantity"))
        if quantity <= 0:
            errors.append("Non-positive quantity")
    except (TypeError, ValueError):
        errors.append("Invalid quantity")

    parsed_date = pd.to_datetime(row.get("order_date"), errors="coerce")
    if pd.isna(parsed_date):
        errors.append("Invalid order_date")

    return errors

def split_valid_invalid(df):
    valid_rows = []
    invalid_rows = []
    seen_order_ids = set()

    for _, row in df.iterrows():
        row_dict = row.to_dict()
        errors = validate_order_row(row_dict, seen_order_ids)
        if errors:
            row_dict["error_message"] = "; ".join(errors)
            invalid_rows.append(row_dict)
        else:
            valid_rows.append(row_dict)

    valid_df = pd.DataFrame(valid_rows)
    invalid_df = pd.DataFrame(invalid_rows)
    return valid_df, invalid_df

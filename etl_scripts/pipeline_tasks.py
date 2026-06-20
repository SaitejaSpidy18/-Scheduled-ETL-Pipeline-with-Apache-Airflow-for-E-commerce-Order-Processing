import json
import logging
import os
from datetime import datetime

import pandas as pd
from airflow.hooks.base import BaseHook
import mysql.connector

from etl_scripts.data_validation import split_valid_invalid
from etl_scripts.transform_logic import prepare_fact_orders

logger = logging.getLogger(__name__)

RAW_DIR = "/opt/airflow/data/raw_orders"
TEMP_VALID_FILE = "/opt/airflow/data/valid_orders.csv"

def get_mysql_connection():
    conn = BaseHook.get_connection("mysql_ecommerce_data")
    return mysql.connector.connect(
        host=conn.host,
        port=conn.port or 3306,
        user=conn.login,
        password=conn.password,
        database=conn.schema,
    )

def ingest_raw_data(**context):
    connection = get_mysql_connection()
    cursor = connection.cursor()

    total_ingested = 0
    files = [f for f in os.listdir(RAW_DIR) if f.endswith(".csv")]

    for file_name in files:
        file_path = os.path.join(RAW_DIR, file_name)
        df = pd.read_csv(file_path)

        for _, row in df.iterrows():
            cursor.execute(
                """
                INSERT INTO raw_orders (
                    order_id, customer_id, product_name, item_price, quantity, order_date, load_timestamp
                )
                VALUES (%s, %s, %s, %s, %s, %s, %s)
                ON DUPLICATE KEY UPDATE
                    customer_id = VALUES(customer_id),
                    product_name = VALUES(product_name),
                    item_price = VALUES(item_price),
                    quantity = VALUES(quantity),
                    order_date = VALUES(order_date),
                    load_timestamp = VALUES(load_timestamp)
                """,
                (
                    None if pd.isna(row.get("order_id")) or str(row.get("order_id")).strip() == "" else str(row.get("order_id")),
                    row.get("customer_id"),
                    row.get("product_name"),
                    None if pd.isna(row.get("item_price")) else float(row.get("item_price")),
                    None if pd.isna(row.get("quantity")) else int(row.get("quantity")),
                    None if pd.isna(pd.to_datetime(row.get("order_date"), errors="coerce")) else pd.to_datetime(row.get("order_date")).to_pydatetime(),
                    datetime.utcnow(),
                ),
            )
            total_ingested += 1

    connection.commit()
    cursor.close()
    connection.close()

    logger.info("Ingested %s records into raw_orders", total_ingested)

def transform_and_validate_data(**context):
    connection = get_mysql_connection()

    query = """
    SELECT r.order_id, r.customer_id, r.product_name, r.item_price, r.quantity, r.order_date
    FROM raw_orders r
    LEFT JOIN fact_orders f ON r.order_id = f.order_id
    WHERE f.order_id IS NULL
    """
    df = pd.read_sql(query, connection)

    if df.empty:
        pd.DataFrame(columns=["order_id", "customer_id", "product_name", "total_order_value", "order_date"]).to_csv(TEMP_VALID_FILE, index=False)
        context["ti"].xcom_push(key="valid_file_path", value=TEMP_VALID_FILE)
        logger.info("No new records found for transformation")
        connection.close()
        return

    valid_df, invalid_df = split_valid_invalid(df)

    cursor = connection.cursor()
    quarantined_count = 0

    for _, row in invalid_df.iterrows():
        source_data = row.drop(labels=["error_message"]).to_dict()
        cursor.execute(
            """
            INSERT INTO error_records (source_data, error_message, detected_at)
            VALUES (%s, %s, %s)
            """,
            (
                json.dumps(source_data, default=str),
                row["error_message"],
                datetime.utcnow(),
            ),
        )
        quarantined_count += 1

    fact_ready_df = prepare_fact_orders(valid_df) if not valid_df.empty else pd.DataFrame(
        columns=["order_id", "customer_id", "product_name", "total_order_value", "order_date"]
    )
    fact_ready_df.to_csv(TEMP_VALID_FILE, index=False)
    context["ti"].xcom_push(key="valid_file_path", value=TEMP_VALID_FILE)

    connection.commit()
    cursor.close()
    connection.close()

    logger.info("Transformed %s valid records", len(fact_ready_df))
    logger.info("Quarantined %s invalid records", quarantined_count)

def load_fact_data_incrementally(**context):
    file_path = context["ti"].xcom_pull(task_ids="transform_and_validate_data", key="valid_file_path")
    df = pd.read_csv(file_path)

    if df.empty:
        logger.info("No valid records to load into fact_orders")
        return

    connection = get_mysql_connection()
    cursor = connection.cursor()

    load_count = 0

    for _, row in df.iterrows():
        cursor.execute(
            """
            INSERT INTO fact_orders (
                order_id, customer_id, product_name, total_order_value, order_date, processed_timestamp
            )
            VALUES (%s, %s, %s, %s, %s, %s)
            ON DUPLICATE KEY UPDATE
                customer_id = VALUES(customer_id),
                product_name = VALUES(product_name),
                total_order_value = VALUES(total_order_value),
                order_date = VALUES(order_date),
                processed_timestamp = VALUES(processed_timestamp)
            """,
            (
                row["order_id"],
                row["customer_id"],
                row["product_name"],
                float(row["total_order_value"]),
                pd.to_datetime(row["order_date"]).to_pydatetime(),
                datetime.utcnow(),
            ),
        )
        load_count += 1

    connection.commit()
    cursor.close()
    connection.close()

    logger.info("Loaded %s records into fact_orders", load_count)

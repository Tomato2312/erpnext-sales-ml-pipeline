"""Prefect flow for the first end-to-end ETL milestone."""

from pathlib import Path

import pandas as pd
from prefect import flow, task

from erpnext_sales_ml.config import get_settings
from erpnext_sales_ml.etl.load import write_duckdb_table
from erpnext_sales_ml.etl.transform import clean_sales_lines


@task(retries=2, retry_delay_seconds=10)
def read_raw_sales(path: Path) -> pd.DataFrame:
    return pd.read_csv(path)


@task
def transform_sales(frame: pd.DataFrame) -> pd.DataFrame:
    return clean_sales_lines(frame)


@task
def persist_sales(frame: pd.DataFrame) -> int:
    write_duckdb_table(frame, "fact_sales", get_settings().feature_store_path)
    return len(frame)


@flow(name="erpnext-sales-etl", log_prints=True)
def sales_etl_flow(raw_path: str = "data/raw/sales.csv") -> int:
    """Load the development extract; replace the reader with ERPNext extraction in milestone 2."""

    raw = read_raw_sales(Path(raw_path))
    cleaned = transform_sales(raw)
    row_count = persist_sales(cleaned)
    print(f"Loaded {row_count} clean sales rows")
    return row_count


if __name__ == "__main__":
    sales_etl_flow()

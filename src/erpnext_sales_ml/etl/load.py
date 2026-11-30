"""Feature-store persistence."""

from pathlib import Path

import duckdb
import pandas as pd


def write_duckdb_table(frame: pd.DataFrame, table_name: str, database_path: Path) -> None:
    """Replace an analytical table atomically inside a local DuckDB database."""

    if not table_name.replace("_", "").isalnum():
        raise ValueError("table_name may contain only letters, numbers, and underscores")
    database_path.parent.mkdir(parents=True, exist_ok=True)
    with duckdb.connect(str(database_path)) as connection:
        connection.register("incoming_frame", frame)
        connection.execute(f"CREATE OR REPLACE TABLE {table_name} AS SELECT * FROM incoming_frame")
        connection.unregister("incoming_frame")


def read_duckdb_table(table_name: str, database_path: Path) -> pd.DataFrame:
    if not table_name.replace("_", "").isalnum():
        raise ValueError("Invalid table name")
    with duckdb.connect(str(database_path), read_only=True) as connection:
        return connection.execute(f"SELECT * FROM {table_name}").df()

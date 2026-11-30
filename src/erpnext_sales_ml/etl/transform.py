"""Cleaning and normalization for analytical sales data."""

import pandas as pd

REQUIRED_SALES_COLUMNS = {
    "invoice_id",
    "customer_id",
    "item_code",
    "order_date",
    "quantity",
    "unit_price",
    "discount_amount",
    "net_amount",
}


def clean_sales_lines(frame: pd.DataFrame) -> pd.DataFrame:
    """Validate, type, and de-duplicate invoice line data."""

    missing = REQUIRED_SALES_COLUMNS.difference(frame.columns)
    if missing:
        raise ValueError(f"Missing sales columns: {sorted(missing)}")

    sales = frame.copy()
    sales["order_date"] = pd.to_datetime(sales["order_date"], errors="coerce")
    numeric = ["quantity", "unit_price", "discount_amount", "net_amount"]
    sales[numeric] = sales[numeric].apply(pd.to_numeric, errors="coerce")
    sales = sales.dropna(subset=["invoice_id", "customer_id", "item_code", "order_date"])
    sales = sales[(sales["quantity"] > 0) & (sales["net_amount"] >= 0)]
    sales = sales.drop_duplicates(subset=["invoice_id", "item_code"], keep="last")
    return sales.sort_values(["order_date", "invoice_id", "item_code"]).reset_index(drop=True)

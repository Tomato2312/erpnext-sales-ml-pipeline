"""Incremental extraction from ERPNext."""

from datetime import datetime
from typing import Any

import pandas as pd

from erpnext_sales_ml.erpnext.client import ERPNextClient


def extract_sales_invoices(
    client: ERPNextClient,
    modified_after: datetime | None = None,
) -> pd.DataFrame:
    filters: list[list[Any]] = [["docstatus", "=", 1]]
    if modified_after:
        filters.append(["modified", ">=", modified_after.isoformat(sep=" ")])

    invoices = list(
        client.iter_documents(
            "Sales Invoice",
            fields=[
                "name",
                "customer",
                "posting_date",
                "posting_time",
                "currency",
                "grand_total",
                "net_total",
                "modified",
            ],
            filters=filters,
        )
    )
    return pd.DataFrame(invoices)


def extract_items(client: ERPNextClient) -> pd.DataFrame:
    rows = client.iter_documents(
        "Item",
        fields=["name", "item_code", "item_name", "item_group", "stock_uom", "modified"],
    )
    return pd.DataFrame(rows)

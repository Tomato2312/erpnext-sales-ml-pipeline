import pandas as pd
import pytest

from erpnext_sales_ml.etl.transform import clean_sales_lines


def test_clean_sales_rejects_missing_columns() -> None:
    with pytest.raises(ValueError, match="Missing sales columns"):
        clean_sales_lines(pd.DataFrame({"invoice_id": ["SINV-1"]}))


def test_clean_sales_drops_invalid_and_duplicate_rows() -> None:
    frame = pd.DataFrame(
        [
            ["SINV-1", "C-1", "SKU-1", "2026-01-01", 2, 10, 0, 20],
            ["SINV-1", "C-1", "SKU-1", "2026-01-01", 2, 10, 1, 19],
            ["SINV-2", "C-1", "SKU-2", "2026-01-02", -1, 10, 0, -10],
        ],
        columns=[
            "invoice_id",
            "customer_id",
            "item_code",
            "order_date",
            "quantity",
            "unit_price",
            "discount_amount",
            "net_amount",
        ],
    )
    result = clean_sales_lines(frame)
    assert len(result) == 1
    assert result.iloc[0]["net_amount"] == 19

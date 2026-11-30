import pandas as pd

from erpnext_sales_ml.features.churn import build_churn_dataset, build_rfm_features
from erpnext_sales_ml.features.demand import build_demand_features


def _sales() -> pd.DataFrame:
    return pd.DataFrame(
        {
            "invoice_id": ["I-1", "I-2", "I-3", "I-4"],
            "customer_id": ["C-1", "C-1", "C-1", "C-2"],
            "item_code": ["SKU-1", "SKU-1", "SKU-1", "SKU-1"],
            "order_date": ["2026-01-01", "2026-01-05", "2026-02-01", "2026-01-03"],
            "quantity": [1, 2, 100, 3],
            "unit_price": [10, 10, 10, 10],
            "discount_amount": [0, 0, 0, 0],
            "net_amount": [10, 20, 1000, 30],
        }
    )


def test_rfm_ignores_future_sales() -> None:
    features = build_rfm_features(_sales(), pd.Timestamp("2026-01-10"))
    customer = features.set_index("customer_id").loc["C-1"]
    assert customer["frequency"] == 2
    assert customer["monetary_value"] == 30


def test_churn_label_uses_only_future_horizon() -> None:
    dataset = build_churn_dataset(_sales(), pd.Timestamp("2026-01-10"), horizon_days=30)
    labels = dataset.set_index("customer_id")["churned"].to_dict()
    assert labels == {"C-1": 0, "C-2": 1}


def test_demand_rolling_mean_excludes_current_day() -> None:
    features = build_demand_features(_sales(), lags=(1,), windows=(2,), horizon_days=1)
    row = features[
        (features["item_code"] == "SKU-1")
        & (features["order_date"] == pd.Timestamp("2026-01-03"))
    ].iloc[0]
    assert row["demand_rolling_mean_2"] == 0.5
    assert row["demand_lag_1"] == 0

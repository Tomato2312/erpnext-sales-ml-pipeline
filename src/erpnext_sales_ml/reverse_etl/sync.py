"""Write reviewed predictions to custom ERPNext fields."""

import pandas as pd

from erpnext_sales_ml.erpnext.client import ERPNextClient


def sync_churn_scores(scores: pd.DataFrame, client: ERPNextClient) -> int:
    required = {"customer_id", "churn_probability", "risk_band"}
    if missing := required.difference(scores.columns):
        raise ValueError(f"Missing churn score columns: {sorted(missing)}")
    for row in scores.to_dict(orient="records"):
        client.update_document(
            "Customer",
            row["customer_id"],
            {
                "custom_churn_probability": float(row["churn_probability"]),
                "custom_churn_risk_band": row["risk_band"],
            },
        )
    return len(scores)


def sync_reorder_recommendations(forecasts: pd.DataFrame, client: ERPNextClient) -> int:
    required = {"item_code", "predicted_quantity_7d"}
    if missing := required.difference(forecasts.columns):
        raise ValueError(f"Missing forecast columns: {sorted(missing)}")
    for row in forecasts.to_dict(orient="records"):
        client.update_document(
            "Item",
            row["item_code"],
            {"custom_predicted_demand_7d": float(row["predicted_quantity_7d"])},
        )
    return len(forecasts)

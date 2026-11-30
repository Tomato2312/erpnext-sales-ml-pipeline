"""Customer churn features and labels."""

from datetime import timedelta

import numpy as np
import pandas as pd


def build_rfm_features(sales: pd.DataFrame, observation_date: pd.Timestamp) -> pd.DataFrame:
    """Create one leakage-safe RFM row per customer at an observation date."""

    history = sales[pd.to_datetime(sales["order_date"]) <= observation_date].copy()
    if history.empty:
        return pd.DataFrame(
            columns=[
                "customer_id",
                "recency_days",
                "frequency",
                "monetary_value",
                "average_order_value",
                "purchase_trend",
            ]
        )

    history["order_date"] = pd.to_datetime(history["order_date"])
    invoices = (
        history.groupby(["customer_id", "invoice_id"], as_index=False)
        .agg(order_date=("order_date", "max"), order_value=("net_amount", "sum"))
        .sort_values("order_date")
    )
    grouped = invoices.groupby("customer_id")
    features = grouped.agg(
        last_order_date=("order_date", "max"),
        frequency=("invoice_id", "nunique"),
        monetary_value=("order_value", "sum"),
        average_order_value=("order_value", "mean"),
    ).reset_index()
    features["recency_days"] = (observation_date - features["last_order_date"]).dt.days

    recent_cutoff = observation_date - timedelta(days=30)
    previous_cutoff = observation_date - timedelta(days=60)
    recent = invoices[invoices["order_date"] > recent_cutoff].groupby("customer_id").size()
    previous = invoices[
        (invoices["order_date"] > previous_cutoff) & (invoices["order_date"] <= recent_cutoff)
    ].groupby("customer_id").size()
    features["purchase_trend"] = features["customer_id"].map(recent).fillna(0) - features[
        "customer_id"
    ].map(previous).fillna(0)
    return features.drop(columns="last_order_date")


def build_churn_dataset(
    sales: pd.DataFrame,
    observation_date: pd.Timestamp,
    horizon_days: int = 30,
) -> pd.DataFrame:
    """Label a customer as churned when no purchase occurs in the future horizon."""

    features = build_rfm_features(sales, observation_date)
    future_end = observation_date + timedelta(days=horizon_days)
    dates = pd.to_datetime(sales["order_date"])
    active_customers = set(
        sales.loc[(dates > observation_date) & (dates <= future_end), "customer_id"].unique()
    )
    features["churned"] = (~features["customer_id"].isin(active_customers)).astype(np.int8)
    return features

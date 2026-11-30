"""SKU demand features and multi-day targets."""

import pandas as pd


def build_demand_features(
    sales: pd.DataFrame,
    lags: tuple[int, ...] = (7, 14, 30),
    windows: tuple[int, ...] = (7, 14, 30),
    horizon_days: int = 7,
) -> pd.DataFrame:
    """Build a complete daily SKU panel without leaking same-day or future demand."""

    frame = sales.copy()
    frame["order_date"] = pd.to_datetime(frame["order_date"]).dt.normalize()
    daily = frame.groupby(["item_code", "order_date"], as_index=False).agg(
        demand=("quantity", "sum"),
        average_price=("unit_price", "mean"),
        discount=("discount_amount", "sum"),
    )

    panels: list[pd.DataFrame] = []
    for item_code, item in daily.groupby("item_code"):
        calendar = pd.date_range(item["order_date"].min(), item["order_date"].max(), freq="D")
        panel = item.set_index("order_date").reindex(calendar)
        panel.index.name = "order_date"
        panel["item_code"] = item_code
        panel["demand"] = panel["demand"].fillna(0.0)
        panel["average_price"] = panel["average_price"].ffill().bfill().fillna(0.0)
        panel["discount"] = panel["discount"].fillna(0.0)
        panels.append(panel.reset_index())

    result = pd.concat(panels, ignore_index=True).sort_values(["item_code", "order_date"])
    grouped = result.groupby("item_code", group_keys=False)
    for lag in lags:
        result[f"demand_lag_{lag}"] = grouped["demand"].shift(lag)
    for window in windows:
        result[f"demand_rolling_mean_{window}"] = grouped["demand"].transform(
            lambda values, size=window: values.shift(1).rolling(size, min_periods=1).mean()
        )
    result["day_of_week"] = result["order_date"].dt.dayofweek
    result["month"] = result["order_date"].dt.month
    result["target_next_7d"] = sum(
        grouped["demand"].shift(-step) for step in range(1, horizon_days + 1)
    )
    return result.reset_index(drop=True)

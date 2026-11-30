"""Train reproducible baseline models before adding boosted-model experiments."""

import argparse
from pathlib import Path

import joblib
import pandas as pd
from sklearn.ensemble import HistGradientBoostingRegressor
from sklearn.impute import SimpleImputer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import (
    average_precision_score,
    f1_score,
    mean_absolute_error,
    mean_squared_error,
    roc_auc_score,
)
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import StandardScaler

CHURN_FEATURES = [
    "recency_days",
    "frequency",
    "monetary_value",
    "average_order_value",
    "purchase_trend",
]
DEMAND_FEATURES = [
    "average_price",
    "discount",
    "demand_lag_7",
    "demand_lag_14",
    "demand_lag_30",
    "demand_rolling_mean_7",
    "demand_rolling_mean_14",
    "demand_rolling_mean_30",
    "day_of_week",
    "month",
]


def _time_split(
    frame: pd.DataFrame,
    time_column: str,
    fraction: float = 0.2,
) -> tuple[pd.DataFrame, pd.DataFrame]:
    ordered = frame.sort_values(time_column).reset_index(drop=True)
    boundary = max(1, int(len(ordered) * (1 - fraction)))
    return ordered.iloc[:boundary], ordered.iloc[boundary:]


def train_churn(frame: pd.DataFrame, output: Path) -> dict[str, float]:
    """Train a transparent baseline; replace only after leakage-safe evaluation works."""

    if "observation_date" in frame:
        train, test = _time_split(frame, "observation_date")
    else:
        boundary = max(1, int(len(frame) * 0.8))
        train, test = frame.iloc[:boundary], frame.iloc[boundary:]
    if test.empty:
        raise ValueError("Churn dataset needs at least two rows")

    pipeline = Pipeline(
        [
            ("imputer", SimpleImputer(strategy="median")),
            ("scaler", StandardScaler()),
            ("model", LogisticRegression(class_weight="balanced", max_iter=1000, random_state=42)),
        ]
    )
    pipeline.fit(train[CHURN_FEATURES], train["churned"])
    probability = pipeline.predict_proba(test[CHURN_FEATURES])[:, 1]
    prediction = (probability >= 0.5).astype(int)
    metrics = {
        "roc_auc": float(roc_auc_score(test["churned"], probability)),
        "pr_auc": float(average_precision_score(test["churned"], probability)),
        "f1": float(f1_score(test["churned"], prediction)),
    }
    output.parent.mkdir(parents=True, exist_ok=True)
    joblib.dump({"model": pipeline, "features": CHURN_FEATURES, "metrics": metrics}, output)
    return metrics


def train_demand(frame: pd.DataFrame, output: Path) -> dict[str, float]:
    train, test = _time_split(frame.dropna(subset=["target_next_7d"]), "order_date")
    if test.empty:
        raise ValueError("Demand dataset needs at least two dated rows")

    pipeline = Pipeline(
        [
            ("imputer", SimpleImputer(strategy="median")),
            (
                "model",
                HistGradientBoostingRegressor(
                    learning_rate=0.05,
                    max_iter=200,
                    l2_regularization=0.1,
                    random_state=42,
                ),
            ),
        ]
    )
    pipeline.fit(train[DEMAND_FEATURES], train["target_next_7d"])
    prediction = pipeline.predict(test[DEMAND_FEATURES]).clip(min=0)
    metrics = {
        "mae": float(mean_absolute_error(test["target_next_7d"], prediction)),
        "rmse": float(mean_squared_error(test["target_next_7d"], prediction) ** 0.5),
    }
    output.parent.mkdir(parents=True, exist_ok=True)
    joblib.dump({"model": pipeline, "features": DEMAND_FEATURES, "metrics": metrics}, output)
    return metrics


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--task", choices=["churn", "demand", "all"], default="all")
    parser.add_argument("--data-dir", type=Path, default=Path("data/processed"))
    parser.add_argument("--model-dir", type=Path, default=Path("models"))
    args = parser.parse_args()

    if args.task in {"churn", "all"}:
        churn = pd.read_csv(args.data_dir / "churn_training.csv")
        print("Churn metrics:", train_churn(churn, args.model_dir / "churn.joblib"))
    if args.task in {"demand", "all"}:
        demand = pd.read_csv(args.data_dir / "demand_training.csv")
        print("Demand metrics:", train_demand(demand, args.model_dir / "demand.joblib"))


if __name__ == "__main__":
    main()

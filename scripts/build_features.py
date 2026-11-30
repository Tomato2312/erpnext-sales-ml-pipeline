"""Build development training datasets from the cleaned sales extract."""

import argparse
from pathlib import Path

import pandas as pd

from erpnext_sales_ml.etl.transform import clean_sales_lines
from erpnext_sales_ml.features.churn import build_churn_dataset
from erpnext_sales_ml.features.demand import build_demand_features


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--input", type=Path, default=Path("data/raw/sales.csv"))
    parser.add_argument("--output-dir", type=Path, default=Path("data/processed"))
    parser.add_argument("--churn-horizon", type=int, default=30)
    args = parser.parse_args()

    sales = clean_sales_lines(pd.read_csv(args.input))
    max_date = pd.to_datetime(sales["order_date"]).max().normalize()
    observation_date = max_date - pd.Timedelta(days=args.churn_horizon)
    churn = build_churn_dataset(sales, observation_date, args.churn_horizon)
    churn["observation_date"] = observation_date
    demand = build_demand_features(sales)

    args.output_dir.mkdir(parents=True, exist_ok=True)
    churn.to_csv(args.output_dir / "churn_training.csv", index=False)
    demand.to_csv(args.output_dir / "demand_training.csv", index=False)
    print(f"Created {len(churn):,} churn rows and {len(demand):,} demand rows")


if __name__ == "__main__":
    main()

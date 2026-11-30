"""Generate reproducible ERP-like sales and inventory extracts for local development."""

import argparse
from pathlib import Path

import numpy as np
import pandas as pd


def generate_sales(customers: int, items: int, days: int, seed: int = 42) -> pd.DataFrame:
    rng = np.random.default_rng(seed)
    end_date = pd.Timestamp.now().normalize()
    dates = pd.date_range(end=end_date, periods=days, freq="D")
    customer_ids = np.array([f"CUST-{index:04d}" for index in range(1, customers + 1)])
    item_codes = np.array([f"SKU-{index:04d}" for index in range(1, items + 1)])
    base_prices = dict(zip(item_codes, rng.uniform(5, 250, size=items), strict=True))

    # Some customers stop purchasing early, creating a realistic churn signal.
    active_until = {
        customer: end_date - pd.Timedelta(days=int(rng.choice([0, 0, 0, 15, 35, 60])))
        for customer in customer_ids
    }
    rows: list[dict[str, object]] = []
    invoice_number = 1
    for date in dates:
        active = [customer for customer in customer_ids if active_until[customer] >= date]
        if not active:
            continue
        order_count = int(rng.poisson(max(3, customers / 15)))
        for _ in range(order_count):
            invoice_id = f"SINV-{invoice_number:07d}"
            invoice_number += 1
            customer_id = str(rng.choice(active))
            chosen_items = rng.choice(item_codes, size=int(rng.integers(1, 5)), replace=False)
            for item_code in chosen_items:
                quantity = int(rng.integers(1, 8))
                unit_price = float(base_prices[str(item_code)])
                discount_rate = float(rng.choice([0, 0, 0, 0.05, 0.1, 0.15]))
                gross = quantity * unit_price
                discount = gross * discount_rate
                rows.append(
                    {
                        "invoice_id": invoice_id,
                        "customer_id": customer_id,
                        "item_code": str(item_code),
                        "order_date": date.date().isoformat(),
                        "quantity": quantity,
                        "unit_price": round(unit_price, 2),
                        "discount_amount": round(discount, 2),
                        "net_amount": round(gross - discount, 2),
                    }
                )
    return pd.DataFrame(rows)


def generate_inventory(sales: pd.DataFrame, seed: int = 42) -> pd.DataFrame:
    rng = np.random.default_rng(seed + 1)
    items = sorted(sales["item_code"].unique())
    return pd.DataFrame(
        {
            "item_code": items,
            "warehouse": "Stores - DEMO",
            "available_quantity": rng.integers(0, 300, size=len(items)),
            "reorder_level": rng.integers(10, 80, size=len(items)),
            "snapshot_date": pd.Timestamp.now().date().isoformat(),
        }
    )


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--customers", type=int, default=300)
    parser.add_argument("--items", type=int, default=80)
    parser.add_argument("--days", type=int, default=180)
    parser.add_argument("--seed", type=int, default=42)
    parser.add_argument("--output-dir", type=Path, default=Path("data/raw"))
    args = parser.parse_args()

    args.output_dir.mkdir(parents=True, exist_ok=True)
    sales = generate_sales(args.customers, args.items, args.days, args.seed)
    inventory = generate_inventory(sales, args.seed)
    sales.to_csv(args.output_dir / "sales.csv", index=False)
    inventory.to_csv(args.output_dir / "inventory.csv", index=False)
    print(f"Generated {len(sales):,} sales lines and {len(inventory):,} inventory rows")


if __name__ == "__main__":
    main()

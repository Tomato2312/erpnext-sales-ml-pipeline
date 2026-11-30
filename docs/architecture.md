# Architecture and data contracts

## Design principles

1. Keep ERPNext as the operational source of truth.
2. Make every extract incremental and replayable.
3. Separate raw, cleaned, feature, prediction, and reverse-ETL layers.
4. Split training and validation by time; never randomly mix future transactions into past data.
5. Persist model metadata with each artifact so API inputs remain reproducible.

## Component flow

| Layer | Input | Output | Responsibility |
|---|---|---|---|
| ERPNext | Business activity | Customers, Items, Sales Invoices, Stock Ledger | Operational records |
| Extraction | ERPNext REST API | Timestamped raw snapshots | Pagination, watermarks, retries |
| Transformation | Raw documents | `fact_sales`, inventory snapshots | Types, keys, de-duplication, quality checks |
| Feature engineering | Clean tables | Customer and daily-SKU features | Leakage-safe calculations |
| Modeling | Versioned feature sets | Model artifact + metrics | Time-aware validation and selection |
| Serving | Feature payload | Prediction response | Input validation and model inference |
| Reverse ETL | Reviewed predictions | ERPNext custom fields | Idempotent operational updates |

## Canonical sales-line contract

| Column | Type | Rule |
|---|---|---|
| `invoice_id` | string | ERPNext Sales Invoice key |
| `customer_id` | string | ERPNext Customer key |
| `item_code` | string | ERPNext Item key |
| `order_date` | datetime | Invoice posting timestamp |
| `quantity` | float | Must be positive for a submitted sale |
| `unit_price` | float | Non-negative transaction price |
| `discount_amount` | float | Line-level discount amount |
| `net_amount` | float | Amount after discount |

## Leakage controls

- Customer features use transactions at or before the observation timestamp.
- The churn label uses only purchases after the observation timestamp and within the next 30 days.
- Demand lag and rolling features are shifted by at least one day.
- Model evaluation uses a chronological holdout or rolling backtest.
- Data quality tests run before training; invalid rows are quarantined rather than silently imputed.

## ERPNext custom fields

Create these fields only in a development site first:

| DocType | Field | Type |
|---|---|---|
| Customer | `custom_churn_probability` | Float |
| Customer | `custom_churn_risk_band` | Select: low/medium/high |
| Item | `custom_predicted_demand_7d` | Float |
| Item | `custom_reorder_recommendation` | Float or Int |

Reverse ETL should update these fields only after a prediction batch passes validation.

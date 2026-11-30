# 60-day implementation roadmap

## Days 1–10 — ERPNext and data preparation

- Deploy a local ERPNext development environment.
- Map Customer, Item, Sales Invoice, Sales Invoice Item, Warehouse, and Stock Ledger Entry.
- Load synthetic or public e-commerce transactions through a repeatable seeder.
- Define raw-table schemas and data-quality expectations.

**Exit criteria:** submitted invoices and inventory records can be queried through the REST API.

## Days 11–20 — Incremental ETL

- Replace the CSV development reader with ERPNext extraction tasks.
- Add modified-time watermarks, pagination, retries, and raw snapshots.
- Normalize invoice headers and lines into `fact_sales`.
- Persist clean analytical tables in PostgreSQL or DuckDB.

**Exit criteria:** a Prefect deployment can run twice without duplicating records.

## Days 21–30 — Feature engineering

- Generate RFM and customer trend features at multiple observation dates.
- Build a complete daily SKU panel and demand lag/rolling features.
- Add time-aware labels and data-quality tests.
- Version feature definitions and training dataset snapshots.

**Exit criteria:** training data is reproducible and passes leakage checks.

## Days 31–42 — Machine learning

- Establish logistic-regression and histogram-gradient-boosting baselines.
- Compare XGBoost, LightGBM, and CatBoost under identical time splits.
- Tune only the strongest candidate with a bounded Optuna study.
- Report ROC-AUC, PR-AUC, F1, MAE, RMSE, and MAPE with business interpretation.
- Produce SHAP global and local explanations.

**Exit criteria:** selected models outperform simple baselines on untouched time periods.

## Days 43–52 — Deployment

- Save validated artifacts and metadata.
- Complete FastAPI single and batch endpoints.
- Add API tests, structured logging, and container health checks.
- Build Streamlit churn and demand views.

**Exit criteria:** Docker Compose starts the API and dashboard, and sample requests succeed.

## Days 53–60 — ERPNext integration and finalization

- Create custom ERPNext fields on a development site.
- Add idempotent, auditable reverse-ETL jobs.
- Run an end-to-end demonstration and failure-recovery test.
- Finalize experiment tables, screenshots, report, and presentation.

**Exit criteria:** one scheduled run moves new ERPNext data through prediction and back to ERPNext.

## Thesis extensions

- MLflow experiment tracking and model registry.
- Evidently drift and data-quality monitoring.
- Automated retraining with promotion gates.
- Temporal Fusion Transformer or N-BEATS forecasting.
- Recommendations and personalized retention actions.

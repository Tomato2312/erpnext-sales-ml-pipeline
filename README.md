# ERPNext Sales ML Pipeline

An end-to-end data and machine-learning project that extracts sales data from ERPNext, builds analytics-ready features, predicts 30-day customer churn, forecasts 7-day SKU demand, and writes actionable results back to ERPNext.

> Project III scope: build a complete, simplified prototype in 60 days. Advanced MLOps components are intentionally kept as optional extensions.

## What this repository delivers

- Incremental ERPNext extraction and transformation orchestrated with Prefect.
- PostgreSQL/DuckDB-ready analytical tables.
- RFM and customer-behaviour features for churn prediction.
- Lag and rolling-window features for SKU-level demand forecasting.
- Baseline training pipelines with extension points for XGBoost, LightGBM, CatBoost, Optuna, and SHAP.
- FastAPI inference endpoints and a Streamlit dashboard.
- Reverse ETL clients for churn scores and reorder recommendations.
- Docker, tests, linting, and CI scaffolding.

## Architecture

```mermaid
flowchart LR
    A[ERPNext] --> B[Prefect ETL]
    B --> C[(Feature Store)]
    C --> D[Churn Model]
    C --> E[Demand Model]
    D --> F[FastAPI]
    E --> F
    F --> G[Streamlit]
    F --> H[Reverse ETL]
    H --> A
```

See [docs/architecture.md](docs/architecture.md) for data contracts and component responsibilities.

## Repository structure

```text
.
├── configs/                 # Versioned, non-secret configuration
├── data/                    # Local raw/processed data (contents ignored)
├── docs/                    # Architecture and 60-day roadmap
├── infra/erpnext/           # ERPNext deployment notes
├── models/                  # Trained artifacts (contents ignored)
├── notebooks/               # Exploration only; production logic stays in src/
├── scripts/                 # Runnable project utilities
├── src/erpnext_sales_ml/
│   ├── api/                 # FastAPI service
│   ├── dashboard/           # Streamlit application
│   ├── erpnext/             # ERPNext REST client
│   ├── etl/                 # Extract, transform, load, Prefect flow
│   ├── features/            # Churn and demand feature engineering
│   ├── modeling/            # Training and artifact persistence
│   └── reverse_etl/         # Write predictions back to ERPNext
└── tests/                   # Automated tests
```

## Quick start

### 1. Create the environment

```bash
python -m venv .venv
source .venv/bin/activate  # Windows: .venv\Scripts\activate
python -m pip install --upgrade pip
pip install -e ".[dev]"
```

### 2. Configure local secrets

```bash
cp .env.example .env
```

Set `ERPNEXT_BASE_URL`, `ERPNEXT_API_KEY`, and `ERPNEXT_API_SECRET`. Never commit `.env`.

### 3. Generate development data

```bash
python scripts/generate_synthetic_data.py --customers 300 --items 80 --days 180
```

### 4. Run tests and quality checks

```bash
pytest
ruff check .
```

### 5. Start local services

```bash
docker compose up --build
```

- API docs: <http://localhost:8000/docs>
- Dashboard: <http://localhost:8501>
- PostgreSQL: `localhost:5432`

To run without Docker:

```bash
uvicorn erpnext_sales_ml.api.main:app --reload
streamlit run src/erpnext_sales_ml/dashboard/app.py
```

## Main workflows

### Run the ETL flow

```bash
python -m erpnext_sales_ml.etl.flow
```

### Train baseline models

```bash
python -m erpnext_sales_ml.modeling.train --task all
```

### API contract

| Endpoint | Purpose |
|---|---|
| `GET /health` | Service and model readiness |
| `POST /predict/churn` | Return churn probability and risk band |
| `POST /forecast/demand` | Return 7-day SKU demand forecast |

## Evaluation targets

| Task | Primary metrics | Validation rule |
|---|---|---|
| Customer churn | ROC-AUC, PR-AUC, F1 | Time-based holdout; no future purchases in features |
| SKU demand | MAE, RMSE, MAPE | Rolling time-series backtest by SKU |

## Delivery plan

The staged implementation plan is in [docs/roadmap.md](docs/roadmap.md). The first milestone intentionally uses transparent baselines; boosted models and SHAP are added only after leakage-safe datasets and reproducible evaluation are working.

## Security notes

- Keep ERPNext credentials in environment variables or a secret manager.
- Use a dedicated least-privilege ERPNext API user.
- Avoid copying customer PII into analytical tables unless it is required.
- Treat generated predictions as decision support, not automatic business actions, until validated.

## License

MIT — see [LICENSE](LICENSE).

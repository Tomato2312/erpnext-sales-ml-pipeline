"""Inference API for churn risk and SKU demand forecasts."""

from contextlib import asynccontextmanager
from typing import Any

import joblib
import pandas as pd
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field

from erpnext_sales_ml.config import get_settings


class ChurnRequest(BaseModel):
    customer_id: str
    recency_days: float = Field(ge=0)
    frequency: float = Field(ge=0)
    monetary_value: float = Field(ge=0)
    average_order_value: float = Field(ge=0)
    purchase_trend: float


class DemandRequest(BaseModel):
    item_code: str
    average_price: float = Field(ge=0)
    discount: float = Field(ge=0)
    demand_lag_7: float = Field(ge=0)
    demand_lag_14: float = Field(ge=0)
    demand_lag_30: float = Field(ge=0)
    demand_rolling_mean_7: float = Field(ge=0)
    demand_rolling_mean_14: float = Field(ge=0)
    demand_rolling_mean_30: float = Field(ge=0)
    day_of_week: int = Field(ge=0, le=6)
    month: int = Field(ge=1, le=12)


artifacts: dict[str, dict[str, Any]] = {}


@asynccontextmanager
async def lifespan(_: FastAPI):
    settings = get_settings()
    for name in ("churn", "demand"):
        path = settings.model_dir / f"{name}.joblib"
        if path.exists():
            artifacts[name] = joblib.load(path)
    yield
    artifacts.clear()


app = FastAPI(
    title="ERPNext Sales ML API",
    version="0.1.0",
    description="Churn prediction and seven-day SKU demand forecasting.",
    lifespan=lifespan,
)


@app.get("/health")
def health() -> dict[str, Any]:
    return {"status": "ok", "models_loaded": sorted(artifacts)}


@app.post("/predict/churn")
def predict_churn(request: ChurnRequest) -> dict[str, Any]:
    artifact = artifacts.get("churn")
    if not artifact:
        raise HTTPException(status_code=503, detail="Churn model is not loaded")
    row = pd.DataFrame([request.model_dump()])
    probability = float(artifact["model"].predict_proba(row[artifact["features"]])[:, 1][0])
    risk_band = "high" if probability >= 0.7 else "medium" if probability >= 0.4 else "low"
    return {
        "customer_id": request.customer_id,
        "churn_probability": round(probability, 6),
        "risk_band": risk_band,
    }


@app.post("/forecast/demand")
def forecast_demand(request: DemandRequest) -> dict[str, Any]:
    artifact = artifacts.get("demand")
    if not artifact:
        raise HTTPException(status_code=503, detail="Demand model is not loaded")
    row = pd.DataFrame([request.model_dump()])
    forecast = max(0.0, float(artifact["model"].predict(row[artifact["features"]])[0]))
    return {
        "item_code": request.item_code,
        "horizon_days": 7,
        "predicted_quantity": round(forecast, 3),
    }

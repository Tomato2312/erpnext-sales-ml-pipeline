"""Minimal operator dashboard for the prototype."""

import os

import pandas as pd
import requests
import streamlit as st

API_URL = os.getenv("API_URL", "http://localhost:8000").rstrip("/")

st.set_page_config(page_title="ERPNext Sales ML", page_icon="📈", layout="wide")
st.title("ERPNext Sales Intelligence")
st.caption("Customer churn risk and seven-day SKU demand forecasting")

try:
    health = requests.get(f"{API_URL}/health", timeout=5).json()
    st.success(f"API online · loaded models: {', '.join(health['models_loaded']) or 'none'}")
except requests.RequestException:
    st.error("The API is not reachable. Start FastAPI before using the dashboard.")

churn_tab, demand_tab = st.tabs(["Customer churn", "Demand forecast"])

with churn_tab:
    st.subheader("Score one customer")
    with st.form("churn-form"):
        customer_id = st.text_input("Customer ID", "CUST-0001")
        columns = st.columns(5)
        values = {
            "recency_days": columns[0].number_input("Recency", min_value=0.0, value=14.0),
            "frequency": columns[1].number_input("Frequency", min_value=0.0, value=6.0),
            "monetary_value": columns[2].number_input("Monetary", min_value=0.0, value=1200.0),
            "average_order_value": columns[3].number_input(
                "Avg. order", min_value=0.0, value=200.0
            ),
            "purchase_trend": columns[4].number_input("Trend", value=-1.0),
        }
        if st.form_submit_button("Predict churn"):
            response = requests.post(
                f"{API_URL}/predict/churn",
                json={"customer_id": customer_id, **values},
                timeout=10,
            )
            if response.ok:
                result = response.json()
                st.metric("Churn probability", f"{result['churn_probability']:.1%}")
                st.write("Risk band:", result["risk_band"].upper())
            else:
                st.error(response.json().get("detail", "Prediction failed"))

with demand_tab:
    st.subheader("Inspect batch forecasts")
    uploaded = st.file_uploader("Upload API-ready demand features (CSV)", type="csv")
    if uploaded:
        frame = pd.read_csv(uploaded)
        st.dataframe(frame, use_container_width=True)
        st.info("Batch API execution is scheduled for the deployment milestone.")

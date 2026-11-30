.PHONY: install test lint format api dashboard etl seed

install:
	python -m pip install -e ".[dev]"

test:
	pytest

lint:
	ruff check .

format:
	ruff format .
	ruff check --fix .

api:
	uvicorn erpnext_sales_ml.api.main:app --reload

dashboard:
	streamlit run src/erpnext_sales_ml/dashboard/app.py

etl:
	python -m erpnext_sales_ml.etl.flow

seed:
	python scripts/generate_synthetic_data.py

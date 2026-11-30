# Contributing

1. Create a focused branch from `main`.
2. Keep reusable logic in `src/`; notebooks are for exploration only.
3. Add or update tests for every data-contract or feature change.
4. Run `ruff check .` and `pytest` before opening a pull request.
5. Document metric changes with the exact time split and dataset version.

Never commit ERPNext credentials, customer PII, generated model artifacts, or raw production exports.

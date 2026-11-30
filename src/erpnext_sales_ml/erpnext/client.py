"""Small, testable wrapper around the ERPNext REST API."""

from collections.abc import Iterator
from typing import Any

import requests

from erpnext_sales_ml.config import Settings, get_settings


class ERPNextClient:
    """Read and update ERPNext DocTypes using token authentication."""

    def __init__(self, settings: Settings | None = None) -> None:
        self.settings = settings or get_settings()
        self.base_url = self.settings.erpnext_base_url.rstrip("/")
        self.session = requests.Session()
        if self.settings.erpnext_token:
            self.session.headers.update({"Authorization": self.settings.erpnext_token})
        self.session.headers.update({"Accept": "application/json"})

    def _request(self, method: str, path: str, **kwargs: Any) -> dict[str, Any]:
        response = self.session.request(
            method,
            f"{self.base_url}{path}",
            timeout=self.settings.erpnext_timeout_seconds,
            **kwargs,
        )
        response.raise_for_status()
        return response.json()

    def iter_documents(
        self,
        doctype: str,
        *,
        fields: list[str] | None = None,
        filters: list[list[Any]] | None = None,
        page_size: int = 500,
    ) -> Iterator[dict[str, Any]]:
        """Yield every document while handling ERPNext pagination."""

        offset = 0
        while True:
            params: dict[str, Any] = {
                "fields": str(fields or ["*"]).replace("'", '"'),
                "limit_start": offset,
                "limit_page_length": page_size,
                "order_by": "modified asc",
            }
            if filters:
                params["filters"] = str(filters).replace("'", '"')
            payload = self._request("GET", f"/api/resource/{doctype}", params=params)
            rows = payload.get("data", [])
            yield from rows
            if len(rows) < page_size:
                break
            offset += page_size

    def get_document(self, doctype: str, name: str) -> dict[str, Any]:
        return self._request("GET", f"/api/resource/{doctype}/{name}")["data"]

    def update_document(self, doctype: str, name: str, values: dict[str, Any]) -> dict[str, Any]:
        return self._request("PUT", f"/api/resource/{doctype}/{name}", json=values)["data"]

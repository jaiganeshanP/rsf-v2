from __future__ import annotations

import json
from typing import Any
from urllib.parse import urljoin

from sqlalchemy.orm import Session
from app.config import get_settings
from app.models import DataSource
from app.services.collection.connectors.base import BaseConnector, ConnectorResult, FetcherFn


class ApiConnector(BaseConnector):
    """Authorized public REST/JSON API connector."""

    name = "Authorized API Connector"
    connector_type = "api"

    def _get_api_url(self, source: DataSource) -> str:
        if source.api_endpoint:
            if source.api_endpoint.startswith("http"):
                return source.api_endpoint
            return urljoin(source.base_url, source.api_endpoint)
        if "remoteok" in (source.domain or "").lower():
            return "https://remoteok.com/api"
        return source.base_url

    def collect(
        self,
        db: Session,
        source: DataSource,
        *,
        fetcher: FetcherFn | None = None,
        max_pages: int = 5,
        **kwargs: Any,
    ) -> ConnectorResult:
        settings = get_settings()
        api_url = self._get_api_url(source)
        headers = {
            "User-Agent": (source.crawler_config.user_agent if source.crawler_config else settings.collection_default_user_agent),
            "Accept": "application/json, text/plain, */*",
        }
        if source.api_headers_json:
            headers.update(source.api_headers_json)

        timeout = float(source.crawler_config.timeout_seconds if source.crawler_config else 15.0)

        # Fallback fetcher
        if fetcher is None:
            from app.services.collection.crawler import _default_http_fetcher
            fetcher = _default_http_fetcher

        try:
            status, body, resp_headers = fetcher(api_url, headers, timeout)
        except Exception as exc:
            return ConnectorResult(
                raw_items=[],
                pages_fetched=0,
                http_status=0,
                extraction_method="api",
                error=f"API connection failed: {exc}",
                diagnostics={"endpoint": api_url, "exception": str(exc)},
            )

        if status >= 400:
            return ConnectorResult(
                raw_items=[],
                pages_fetched=1,
                http_status=status,
                extraction_method="api",
                headers=resp_headers,
                error=f"API returned HTTP {status}",
                response_body_sample=body[:1000],
                diagnostics={"endpoint": api_url, "http_status": status},
            )

        items: list[dict[str, Any]] = []
        try:
            data = json.loads(body)
            raw_list: list[Any] = []
            if isinstance(data, list):
                raw_list = data
            elif isinstance(data, dict):
                # Search common payload list keys
                for k in ("jobs", "data", "results", "postings", "items"):
                    if isinstance(data.get(k), list):
                        raw_list = data[k]
                        break

            for entry in raw_list:
                if not isinstance(entry, dict):
                    continue
                # Skip legal notices or non-job metadata entries (e.g. RemoteOK 0th item is legal disclaimer)
                title = entry.get("position") or entry.get("title") or entry.get("role") or entry.get("job_title")
                if not title:
                    continue

                item_url = entry.get("url") or entry.get("apply_url") or entry.get("link") or source.base_url
                company = entry.get("company") or entry.get("company_name") or entry.get("employer")
                location = entry.get("location") or entry.get("candidate_required_location") or "Remote"
                date_str = entry.get("date") or entry.get("publication_date") or entry.get("posted_at") or entry.get("created_at")
                desc = entry.get("description") or entry.get("body") or entry.get("snippet") or ""
                skills = entry.get("tags") or entry.get("skills") or entry.get("technologies") or []
                if isinstance(skills, str):
                    skills = [s.strip() for s in skills.split(",") if s.strip()]

                ext_id = str(entry.get("id") or entry.get("slug") or "")

                items.append({
                    "title": title,
                    "company": company,
                    "location": location,
                    "posted_date": date_str,
                    "description": desc,
                    "skills": skills,
                    "item_url": item_url,
                    "external_posting_id": ext_id or None,
                    "remote_status": True if "remote" in str(location).lower() else None,
                    "employment_type": entry.get("job_type") or entry.get("employment_type"),
                    "salary": entry.get("salary") or entry.get("salary_min"),
                    "extraction_method": "authorized_api",
                })
        except Exception as exc:
            return ConnectorResult(
                raw_items=[],
                pages_fetched=1,
                http_status=status,
                extraction_method="api",
                headers=resp_headers,
                error=f"JSON decoding/parsing error: {exc}",
                response_body_sample=body[:1000],
                diagnostics={"endpoint": api_url, "json_error": str(exc)},
            )

        return ConnectorResult(
            raw_items=items,
            pages_fetched=1,
            http_status=status,
            extraction_method="authorized_api",
            headers=resp_headers,
            response_body_sample=body[:1000],
            diagnostics={
                "endpoint": api_url,
                "parsed_count": len(items),
                "sample_keys": list(items[0].keys()) if items else [],
            },
        )

    def test_connection(
        self,
        source: DataSource,
        *,
        fetcher: FetcherFn | None = None,
    ) -> dict[str, Any]:
        result = self.collect(None, source, fetcher=fetcher, max_pages=1)  # type: ignore[arg-type]
        return {
            "connector": self.name,
            "status": "OK" if result.http_status == 200 and not result.error else "ERROR",
            "http_status": result.http_status,
            "items_found": len(result.raw_items),
            "sample_title": result.raw_items[0]["title"] if result.raw_items else None,
            "error": result.error,
            "diagnostics": result.diagnostics,
        }


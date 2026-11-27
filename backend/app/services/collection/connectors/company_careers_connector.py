from __future__ import annotations

import json
from typing import Any
from urllib.parse import urlparse

from sqlalchemy.orm import Session
from app.config import get_settings
from app.models import DataSource
from app.services.collection.connectors.base import BaseConnector, ConnectorResult, FetcherFn


class CompanyCareersConnector(BaseConnector):
    """Connector for authorized company career platforms (Greenhouse, Lever, Ashby, etc.)."""

    name = "Company Careers Connector"
    connector_type = "company_careers"

    def _detect_board_api(self, source: DataSource) -> str | None:
        url = source.base_url.lower()
        parsed = urlparse(url)
        path_parts = [p for p in parsed.path.split("/") if p]

        # Greenhouse: boards.greenhouse.io/<token> -> boards-api.greenhouse.io/v1/boards/<token>/jobs
        if "greenhouse.io" in parsed.netloc:
            token = path_parts[0] if path_parts else None
            if token and token != "embed":
                return f"https://boards-api.greenhouse.io/v1/boards/{token}/jobs?content=true"

        # Lever: jobs.lever.co/<token> -> api.lever.co/v0/postings/<token>
        if "lever.co" in parsed.netloc:
            token = path_parts[0] if path_parts else None
            if token:
                return f"https://api.lever.co/v0/postings/{token}?mode=json"

        return None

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
        api_url = self._detect_board_api(source) or source.base_url
        headers = {
            "User-Agent": (source.crawler_config.user_agent if source.crawler_config else settings.collection_default_user_agent),
            "Accept": "application/json, text/plain, */*",
        }
        timeout = float(source.crawler_config.timeout_seconds if source.crawler_config else 15.0)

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
                extraction_method="company_careers",
                error=f"Career board connection failed: {exc}",
                diagnostics={"api_url": api_url, "exception": str(exc)},
            )

        if status >= 400:
            return ConnectorResult(
                raw_items=[],
                pages_fetched=1,
                http_status=status,
                extraction_method="company_careers",
                headers=resp_headers,
                error=f"Career board returned HTTP {status}",
                response_body_sample=body[:1000],
                diagnostics={"api_url": api_url, "http_status": status},
            )

        items: list[dict[str, Any]] = []
        try:
            data = json.loads(body)
            # Greenhouse format: {"jobs": [...]}
            if isinstance(data, dict) and "jobs" in data:
                for j in data["jobs"]:
                    title = j.get("title")
                    if not title:
                        continue
                    loc = j.get("location", {}).get("name") if isinstance(j.get("location"), dict) else str(j.get("location") or "")
                    items.append({
                        "title": title,
                        "company": source.name,
                        "location": loc or "Global",
                        "posted_date": j.get("updated_at"),
                        "description": j.get("content") or "",
                        "skills": [],
                        "item_url": j.get("absolute_url") or source.base_url,
                        "external_posting_id": str(j.get("id") or ""),
                        "extraction_method": "greenhouse_api",
                    })
            # Lever format: [{"text": "title", "hostedUrl": "...", "categories": {...}}]
            elif isinstance(data, list):
                for j in data:
                    title = j.get("text") or j.get("title")
                    if not title:
                        continue
                    cats = j.get("categories") or {}
                    loc = cats.get("location") if isinstance(cats, dict) else None
                    team = cats.get("team") if isinstance(cats, dict) else None
                    items.append({
                        "title": title,
                        "company": source.name,
                        "location": loc or "Global",
                        "posted_date": j.get("createdAt"),
                        "description": j.get("descriptionPlain") or j.get("description") or "",
                        "skills": [team] if team else [],
                        "item_url": j.get("hostedUrl") or j.get("applyUrl") or source.base_url,
                        "external_posting_id": str(j.get("id") or ""),
                        "extraction_method": "lever_api",
                    })
        except Exception as exc:
            return ConnectorResult(
                raw_items=[],
                pages_fetched=1,
                http_status=status,
                extraction_method="company_careers",
                headers=resp_headers,
                error=f"Failed parsing career board payload: {exc}",
                response_body_sample=body[:1000],
                diagnostics={"api_url": api_url, "error": str(exc)},
            )

        return ConnectorResult(
            raw_items=items,
            pages_fetched=1,
            http_status=status,
            extraction_method="company_careers_api",
            headers=resp_headers,
            response_body_sample=body[:1000],
            diagnostics={
                "api_url": api_url,
                "postings_count": len(items),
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


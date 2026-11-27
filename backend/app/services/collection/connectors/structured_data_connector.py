from __future__ import annotations

import json
import re
from typing import Any
from urllib.parse import urljoin

from sqlalchemy.orm import Session
from app.config import get_settings
from app.models import DataSource
from app.services.collection.connectors.base import BaseConnector, ConnectorResult, FetcherFn


class StructuredDataConnector(BaseConnector):
    """Connector for publicly available structured data (JSON-LD schema.org/JobPosting, Microdata)."""

    name = "Structured Data Connector"
    connector_type = "structured_data"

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
        target_url = source.base_url
        headers = {
            "User-Agent": (source.crawler_config.user_agent if source.crawler_config else settings.collection_default_user_agent),
            "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8",
        }
        timeout = float(source.crawler_config.timeout_seconds if source.crawler_config else 15.0)

        if fetcher is None:
            from app.services.collection.crawler import _default_http_fetcher
            fetcher = _default_http_fetcher

        try:
            status, body, resp_headers = fetcher(target_url, headers, timeout)
        except Exception as exc:
            return ConnectorResult(
                raw_items=[],
                pages_fetched=0,
                http_status=0,
                extraction_method="structured_data",
                error=f"Fetch failed: {exc}",
                diagnostics={"url": target_url, "exception": str(exc)},
            )

        if status >= 400:
            return ConnectorResult(
                raw_items=[],
                pages_fetched=1,
                http_status=status,
                extraction_method="structured_data",
                headers=resp_headers,
                error=f"Target returned HTTP {status}",
                response_body_sample=body[:1000],
                diagnostics={"url": target_url, "http_status": status},
            )

        items: list[dict[str, Any]] = []

        # Find JSON-LD script blocks: <script type="application/ld+json">
        script_matches = re.findall(
            r'<script[^>]*type=[\'"]application/ld\+json[\'"][^>]*>([\s\S]*?)</script>',
            body,
            re.IGNORECASE,
        )

        for script_content in script_matches:
            cleaned = script_content.strip()
            if not cleaned:
                continue
            try:
                parsed = json.loads(cleaned)
                candidates: list[dict[str, Any]] = []
                if isinstance(parsed, dict):
                    if parsed.get("@graph"):
                        candidates = [g for g in parsed["@graph"] if isinstance(g, dict)]
                    else:
                        candidates = [parsed]
                elif isinstance(parsed, list):
                    candidates = [c for c in parsed if isinstance(c, dict)]

                for c in candidates:
                    type_val = c.get("@type")
                    is_job = False
                    if isinstance(type_val, str) and "JobPosting" in type_val:
                        is_job = True
                    elif isinstance(type_val, list) and any("JobPosting" in str(t) for t in type_val):
                        is_job = True

                    if is_job:
                        title = c.get("title") or c.get("name")
                        if not title:
                            continue

                        hiring_org = c.get("hiringOrganization")
                        company = hiring_org.get("name") if isinstance(hiring_org, dict) else str(hiring_org or "")

                        job_loc = c.get("jobLocation")
                        loc_str = "Global"
                        if isinstance(job_loc, dict):
                            address = job_loc.get("address")
                            if isinstance(address, dict):
                                loc_str = address.get("addressLocality") or address.get("addressCountry") or "Global"
                            elif isinstance(address, str):
                                loc_str = address

                        desc = c.get("description") or ""
                        # Strip HTML tags from description
                        desc_text = re.sub(r"<[^>]+>", " ", desc).strip()
                        date_posted = c.get("datePosted")
                        item_url = c.get("url") or source.base_url

                        skills = []
                        if c.get("skills"):
                            sk = c["skills"]
                            skills = [s.strip() for s in sk.split(",")] if isinstance(sk, str) else [str(s) for s in sk]
                        elif c.get("qualifications"):
                            q = c["qualifications"]
                            skills = [s.strip() for s in q.split(",")] if isinstance(q, str) else [str(s) for s in q]

                        # Salary
                        salary = None
                        if c.get("baseSalary"):
                            salary = c["baseSalary"]

                        items.append({
                            "title": title,
                            "company": company or None,
                            "location": loc_str,
                            "posted_date": date_posted,
                            "description": desc_text,
                            "skills": skills,
                            "item_url": item_url,
                            "external_posting_id": c.get("identifier") or item_url,
                            "employment_type": c.get("employmentType"),
                            "salary": salary,
                            "extraction_method": "json_ld_job_posting",
                        })
            except Exception:
                continue

        return ConnectorResult(
            raw_items=items,
            pages_fetched=1,
            http_status=status,
            extraction_method="public_structured_data",
            headers=resp_headers,
            response_body_sample=body[:1000],
            diagnostics={
                "url": target_url,
                "script_blocks_scanned": len(script_matches),
                "structured_jobs_found": len(items),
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


from __future__ import annotations

import re
import xml.etree.ElementTree as ET
from typing import Any
from urllib.parse import urljoin

from sqlalchemy.orm import Session
from app.config import get_settings
from app.models import DataSource
from app.services.collection.connectors.base import BaseConnector, ConnectorResult, FetcherFn


class FeedConnector(BaseConnector):
    """Authorized RSS 2.0 and Atom syndication feed connector."""

    name = "Authorized Feed Connector"
    connector_type = "feed"

    def _get_feed_url(self, source: DataSource) -> str:
        if source.feed_url:
            if source.feed_url.startswith("http"):
                return source.feed_url
            return urljoin(source.base_url, source.feed_url)
        # Check domain heuristics
        if "python.org" in (source.domain or "").lower():
            return "https://www.python.org/jobs/feed/rss/"
        if "weworkremotely" in (source.domain or "").lower():
            return "https://weworkremotely.com/categories/remote-programming-jobs.rss"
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
        feed_url = self._get_feed_url(source)
        headers = {
            "User-Agent": (source.crawler_config.user_agent if source.crawler_config else settings.collection_default_user_agent),
            "Accept": "application/rss+xml, application/atom+xml, application/xml, text/xml;q=0.9, */*;q=0.8",
        }
        timeout = float(source.crawler_config.timeout_seconds if source.crawler_config else 15.0)

        if fetcher is None:
            from app.services.collection.crawler import _default_http_fetcher
            fetcher = _default_http_fetcher

        try:
            status, body, resp_headers = fetcher(feed_url, headers, timeout)
        except Exception as exc:
            return ConnectorResult(
                raw_items=[],
                pages_fetched=0,
                http_status=0,
                extraction_method="feed",
                error=f"Feed connection failed: {exc}",
                diagnostics={"feed_url": feed_url, "exception": str(exc)},
            )

        if status >= 400:
            return ConnectorResult(
                raw_items=[],
                pages_fetched=1,
                http_status=status,
                extraction_method="feed",
                headers=resp_headers,
                error=f"Feed endpoint returned HTTP {status}",
                response_body_sample=body[:1000],
                diagnostics={"feed_url": feed_url, "http_status": status},
            )

        items: list[dict[str, Any]] = []
        try:
            # Strip namespaces for unified parsing
            cleaned_body = re.sub(r' xmlns(:\w+)?="[^"]+"', "", body, count=5)
            root = ET.fromstring(cleaned_body)

            # RSS 2.0 items
            rss_items = root.findall(".//item")
            for it in rss_items:
                title = it.findtext("title")
                link = it.findtext("link") or source.base_url
                desc = it.findtext("description") or ""
                pub_date = it.findtext("pubDate")
                categories = [c.text for c in it.findall("category") if c.text]

                # Extract company if present in title e.g. "Role at Company"
                company = None
                if title and " at " in title:
                    parts = title.split(" at ")
                    title = parts[0].strip()
                    company = parts[1].strip()

                items.append({
                    "title": title,
                    "company": company,
                    "location": "Global",
                    "posted_date": pub_date,
                    "description": re.sub(r"<[^>]+>", " ", desc).strip(),
                    "skills": categories,
                    "item_url": link,
                    "external_posting_id": link,
                    "extraction_method": "rss_feed",
                })

            # Atom entries
            if not items:
                atom_entries = root.findall(".//entry")
                for entry in atom_entries:
                    title = entry.findtext("title")
                    link_elem = entry.find("link")
                    link = link_elem.get("href") if link_elem is not None else source.base_url
                    summary = entry.findtext("summary") or entry.findtext("content") or ""
                    updated = entry.findtext("updated") or entry.findtext("published")
                    categories = [c.get("term") for c in entry.findall("category") if c.get("term")]

                    company = None
                    author = entry.find("author")
                    if author is not None:
                        company = author.findtext("name")

                    items.append({
                        "title": title,
                        "company": company,
                        "location": "Global",
                        "posted_date": updated,
                        "description": re.sub(r"<[^>]+>", " ", summary).strip(),
                        "skills": categories,
                        "item_url": link,
                        "external_posting_id": link,
                        "extraction_method": "atom_feed",
                    })

        except Exception as exc:
            return ConnectorResult(
                raw_items=[],
                pages_fetched=1,
                http_status=status,
                extraction_method="feed",
                headers=resp_headers,
                error=f"XML syndication feed parsing failed: {exc}",
                response_body_sample=body[:1000],
                diagnostics={"feed_url": feed_url, "xml_error": str(exc)},
            )

        return ConnectorResult(
            raw_items=items,
            pages_fetched=1,
            http_status=status,
            extraction_method="authorized_feed",
            headers=resp_headers,
            response_body_sample=body[:1000],
            diagnostics={
                "feed_url": feed_url,
                "parsed_count": len(items),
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


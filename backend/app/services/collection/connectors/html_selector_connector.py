from __future__ import annotations

from typing import Any
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.config import get_settings
from app.models import DataSource, ExtractionRule
from app.services.collection.connectors.base import BaseConnector, ConnectorResult, FetcherFn


class HtmlSelectorConnector(BaseConnector):
    """Permitted HTML extraction connector using administrator-approved ExtractionRules."""

    name = "HTML Selector Connector"
    connector_type = "html_selector"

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
                extraction_method="html_selector",
                error=f"HTTP connection failed: {exc}",
                diagnostics={"url": target_url, "exception": str(exc)},
            )

        if status >= 400:
            return ConnectorResult(
                raw_items=[],
                pages_fetched=1,
                http_status=status,
                extraction_method="html_selector",
                headers=resp_headers,
                error=f"Server returned HTTP {status}",
                response_body_sample=body[:1000],
                diagnostics={"url": target_url, "http_status": status},
            )

        active_rule = None
        if db:
            active_rule = db.execute(
                select(ExtractionRule)
                .where(ExtractionRule.source_id == source.id, ExtractionRule.is_active.is_(True))
                .order_by(ExtractionRule.version.desc())
                .limit(1)
            ).scalar_one_or_none()

        rule_dict = (
            {
                "item_selector": active_rule.item_selector,
                "field_selectors_json": active_rule.field_selectors_json,
            }
            if active_rule
            else {
                "item_selector": ".job-listing, article, .job, [data-job-id]",
                "field_selectors_json": {"title": "h2, h3, a.title", "url": "a"},
            }
        )

        from app.services.collection.crawler import _extract_items_from_html
        items, parsed_html, strat_used = _extract_items_from_html(body, target_url, rule_dict)

        return ConnectorResult(
            raw_items=items,
            pages_fetched=1,
            http_status=status,
            extraction_method=strat_used or "html_selector",
            headers=resp_headers,
            response_body_sample=body[:1000],
            diagnostics={
                "url": target_url,
                "strategy_used": strat_used,
                "items_extracted": len(items),
                "active_rule_version": active_rule.version if active_rule else None,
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


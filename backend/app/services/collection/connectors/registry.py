from __future__ import annotations

import logging
from typing import Any
from sqlalchemy.orm import Session

from app.models import DataSource
from app.services.collection.connectors.base import BaseConnector, ConnectorResult, FetcherFn
from app.services.collection.connectors.api_connector import ApiConnector
from app.services.collection.connectors.feed_connector import FeedConnector
from app.services.collection.connectors.structured_data_connector import StructuredDataConnector
from app.services.collection.connectors.html_selector_connector import HtmlSelectorConnector
from app.services.collection.connectors.company_careers_connector import CompanyCareersConnector
from app.services.collection.connectors.upload_connector import UploadConnector
from app.services.collection.connectors.yellow_connector import YellowConnector

logger = logging.getLogger(__name__)

CONNECTORS: dict[str, BaseConnector] = {
    "api": ApiConnector(),
    "feed": FeedConnector(),
    "rss": FeedConnector(),
    "atom": FeedConnector(),
    "structured_data": StructuredDataConnector(),
    "json_ld": StructuredDataConnector(),
    "html_selector": HtmlSelectorConnector(),
    "html_parser": HtmlSelectorConnector(),
    "company_careers": CompanyCareersConnector(),
    "greenhouse": CompanyCareersConnector(),
    "lever": CompanyCareersConnector(),
    "upload": UploadConnector(),
    "yellow": YellowConnector(),
    "yello": YellowConnector(),
    "yellow_crm": YellowConnector(),
    "yellow_ai": YellowConnector(),
}


def get_connector_for_source(source: DataSource) -> BaseConnector:
    """Resolve the appropriate connector for a DataSource with fallback isolation."""
    # 1. Explicit connector_type field
    conn_type = (source.connector_type or "").lower().strip()
    if conn_type in CONNECTORS:
        return CONNECTORS[conn_type]

    # 2. Check collection_method
    method = (source.collection_method or "").lower().strip()
    if method in CONNECTORS:
        return CONNECTORS[method]

    # 3. Domain and URL heuristics
    url = (source.base_url or "").lower()
    domain = (source.domain or "").lower()

    if "yellow" in domain or "yello.co" in domain or "yellow" in url:
        return CONNECTORS["yellow"]
    if url.endswith(".json") or "/api" in url or "remoteok.com" in domain:
        return CONNECTORS["api"]
    if url.endswith(".rss") or url.endswith(".xml") or "/feed" in url or "python.org" in domain:
        return CONNECTORS["feed"]
    if "greenhouse.io" in domain or "lever.co" in domain or "ashbyhq.com" in domain:
        return CONNECTORS["company_careers"]

    # Default to HTML Selector Connector
    return CONNECTORS["html_selector"]


def list_supported_connectors() -> list[dict[str, Any]]:
    return [
        {
            "id": "api",
            "name": "Authorized Public API",
            "description": "Consumes authorized JSON REST endpoints with pagination & authentication headers.",
            "supported_types": ["REST API", "JSON Feed"],
            "requires_approval": True,
        },
        {
            "id": "feed",
            "name": "Authorized RSS / Atom Feed",
            "description": "Parses XML syndication feeds (RSS 2.0 and Atom) for published job vacancies.",
            "supported_types": ["RSS 2.0", "Atom"],
            "requires_approval": True,
        },
        {
            "id": "structured_data",
            "name": "Public Structured Data (JSON-LD)",
            "description": "Extracts schema.org/JobPosting JSON-LD blocks directly from reachable web pages.",
            "supported_types": ["JSON-LD", "schema.org/JobPosting"],
            "requires_approval": True,
        },
        {
            "id": "html_selector",
            "name": "Permitted HTML Selectors",
            "description": "Crawls permitted HTML pages using admin-approved CSS/DOM extraction rules.",
            "supported_types": ["HTML Pages", "Public Listing"],
            "requires_approval": True,
        },
        {
            "id": "company_careers",
            "name": "Company Career Portals",
            "description": "Connects to public company career systems (Greenhouse, Lever, Ashby, etc.).",
            "supported_types": ["ATS Public Feeds", "Career Boards"],
            "requires_approval": True,
        },
        {
            "id": "upload",
            "name": "Admin Excel / CSV Upload",
            "description": "Ingests administrator-curated spreadsheets and raw job description files.",
            "supported_types": ["CSV", "Excel"],
            "requires_approval": False,
        },
        {
            "id": "yellow",
            "name": "Yellow Enterprise Talent Connector",
            "description": "Consumes authorized Yellow/Yello enterprise recruitment CRM and talent feeds via secure REST API with pagination, incremental synchronization, and audit logging.",
            "supported_types": ["Yellow REST API", "Yello CRM Feed", "JSON Requisitions"],
            "requires_approval": True,
        },
    ]


def execute_isolated_collection(
    db: Session,
    source: DataSource,
    *,
    fetcher: FetcherFn | None = None,
    max_pages: int = 5,
    **kwargs: Any,
) -> ConnectorResult:
    """Execute collection with complete failure isolation: an exception in one connector never halts others."""
    connector = get_connector_for_source(source)
    try:
        return connector.collect(db, source, fetcher=fetcher, max_pages=max_pages, **kwargs)
    except Exception as exc:
        logger.error(f"Connector '{connector.name}' failed on source '{source.name}' ({source.id}): {exc}", exc_info=True)
        return ConnectorResult(
            raw_items=[],
            pages_fetched=0,
            http_status=0,
            extraction_method=connector.connector_type,
            error=f"Isolated connector exception in {connector.name}: {exc}",
            diagnostics={"connector": connector.name, "source_id": source.id, "exception": str(exc)},
        )


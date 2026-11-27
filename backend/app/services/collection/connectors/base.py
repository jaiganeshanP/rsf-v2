from __future__ import annotations

from abc import ABC, abstractmethod
from dataclasses import dataclass, field
from typing import Any, Callable

from sqlalchemy.orm import Session
from app.models import DataSource

FetcherFn = Callable[[str, dict[str, str], float], tuple[int, str, dict[str, str]]]


@dataclass
class ConnectorResult:
    raw_items: list[dict[str, Any]] = field(default_factory=list)
    pages_fetched: int = 0
    http_status: int = 200
    extraction_method: str = "unknown"
    headers: dict[str, str] = field(default_factory=dict)
    error: str | None = None
    diagnostics: dict[str, Any] = field(default_factory=dict)
    response_body_sample: str = ""


class BaseConnector(ABC):
    """Abstract base class for all modular multi-source job intelligence connectors."""

    name: str = "base"
    connector_type: str = "base"

    @abstractmethod
    def collect(
        self,
        db: Session,
        source: DataSource,
        *,
        fetcher: FetcherFn | None = None,
        max_pages: int = 5,
        **kwargs: Any,
    ) -> ConnectorResult:
        """Fetch and extract job items from the source using this connector's authorized method."""
        raise NotImplementedError

    @abstractmethod
    def test_connection(
        self,
        source: DataSource,
        *,
        fetcher: FetcherFn | None = None,
    ) -> dict[str, Any]:
        """Verify connectivity, status code, and payload availability without full ingestion."""
        raise NotImplementedError


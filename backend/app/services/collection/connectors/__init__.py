from app.services.collection.connectors.base import BaseConnector, ConnectorResult, FetcherFn
from app.services.collection.connectors.api_connector import ApiConnector
from app.services.collection.connectors.feed_connector import FeedConnector
from app.services.collection.connectors.structured_data_connector import StructuredDataConnector
from app.services.collection.connectors.html_selector_connector import HtmlSelectorConnector
from app.services.collection.connectors.company_careers_connector import CompanyCareersConnector
from app.services.collection.connectors.upload_connector import UploadConnector
from app.services.collection.connectors.yellow_connector import YellowConnector
from app.services.collection.connectors.registry import (
    CONNECTORS,
    get_connector_for_source,
    list_supported_connectors,
    execute_isolated_collection,
)

__all__ = [
    "BaseConnector",
    "ConnectorResult",
    "FetcherFn",
    "ApiConnector",
    "FeedConnector",
    "StructuredDataConnector",
    "HtmlSelectorConnector",
    "CompanyCareersConnector",
    "UploadConnector",
    "YellowConnector",
    "CONNECTORS",
    "get_connector_for_source",
    "list_supported_connectors",
    "execute_isolated_collection",
]


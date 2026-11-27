from __future__ import annotations

import csv
import io
from typing import Any

from sqlalchemy.orm import Session
from app.models import DataSource
from app.services.collection.connectors.base import BaseConnector, ConnectorResult, FetcherFn


class UploadConnector(BaseConnector):
    """Administrator Excel/CSV file upload connector for raw job descriptions."""

    name = "Admin Upload Connector"
    connector_type = "upload"

    def parse_csv_content(self, csv_text: str, source_name: str = "Admin Upload") -> list[dict[str, Any]]:
        reader = csv.DictReader(io.StringIO(csv_text.strip()))
        items: list[dict[str, Any]] = []
        for idx, row in enumerate(reader):
            # Normalize column names
            clean_row = {k.strip().lower(): v.strip() for k, v in row.items() if k and v}
            title = (
                clean_row.get("title")
                or clean_row.get("job_title")
                or clean_row.get("role")
                or clean_row.get("position")
            )
            if not title:
                continue

            company = clean_row.get("company") or clean_row.get("company_name") or source_name
            location = clean_row.get("location") or clean_row.get("country") or "Global"
            posted_date = clean_row.get("posted_date") or clean_row.get("date")
            desc = (
                clean_row.get("description")
                or clean_row.get("job_description")
                or clean_row.get("jd")
                or clean_row.get("summary")
                or ""
            )
            skills_raw = clean_row.get("skills") or clean_row.get("required_skills") or ""
            skills = [s.strip() for s in skills_raw.split(",") if s.strip()] if skills_raw else []

            ext_id = clean_row.get("external_posting_id") or clean_row.get("id") or f"UPLOAD-{idx + 1}"
            url = clean_row.get("source_url") or clean_row.get("url") or f"https://rsf.internal/uploads/{ext_id}"

            items.append({
                "title": title,
                "company": company,
                "location": location,
                "posted_date": posted_date,
                "description": desc,
                "skills": skills,
                "item_url": url,
                "external_posting_id": ext_id,
                "extraction_method": "admin_upload",
            })
        return items

    def collect(
        self,
        db: Session,
        source: DataSource,
        *,
        fetcher: FetcherFn | None = None,
        max_pages: int = 5,
        csv_content: str | None = None,
        **kwargs: Any,
    ) -> ConnectorResult:
        if not csv_content:
            return ConnectorResult(
                raw_items=[],
                pages_fetched=0,
                http_status=200,
                extraction_method="upload",
                error="No CSV/Excel content supplied for upload connector",
            )

        items = self.parse_csv_content(csv_content, source_name=source.name)
        return ConnectorResult(
            raw_items=items,
            pages_fetched=1,
            http_status=200,
            extraction_method="admin_upload",
            diagnostics={"records_parsed": len(items)},
        )

    def test_connection(
        self,
        source: DataSource,
        *,
        fetcher: FetcherFn | None = None,
    ) -> dict[str, Any]:
        return {
            "connector": self.name,
            "status": "OK",
            "http_status": 200,
            "items_found": 0,
            "error": None,
            "diagnostics": {"note": "Upload connector requires CSV/Excel payload."},
        }


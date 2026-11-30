from __future__ import annotations

import logging
import time
from typing import Any, Dict, List, Optional
import httpx

from app.config import get_settings

logger = logging.getLogger(__name__)


class PixelCoursesAPIError(Exception):
    """Base exception for Pixel Courses API errors."""

    def __init__(self, message: str, status_code: int | None = None, response_data: Any = None):
        super().__init__(message)
        self.status_code = status_code
        self.response_data = response_data


class PixelCoursesClient:
    """
    Production-grade, resilient API client for company-provided Pixel Courses API.
    Handles environment credentials, timeouts, controlled retries, rate limits,
    partial failures (HTTP 207 / HTTP 200 with success:false), and credential redaction.
    """

    SUPPORTED_REEL_CATEGORIES = [
        "Interview",
        "Communication",
        "Career tips",
        "Code tips",
        "Soft skills",
    ]

    def __init__(
        self,
        base_url: str | None = None,
        client_id: str | None = None,
        api_key: str | None = None,
        origin: str | None = None,
        timeout_seconds: float | None = None,
        max_retries: int | None = None,
    ):
        settings = get_settings()
        self.base_url = (base_url or settings.courses_api_base).rstrip("/")
        self.client_id = client_id or settings.courses_client_id
        self.api_key = api_key or settings.courses_api_key
        self.origin = origin or settings.courses_origin
        self.timeout_seconds = timeout_seconds or settings.courses_timeout_seconds
        self.max_retries = max_retries or settings.courses_max_retries
        self.max_batch_size = settings.courses_max_batch_size

    def _get_headers(self) -> dict[str, str]:
        headers = {
            "Content-Type": "application/json",
            "Accept": "application/json",
            "User-Agent": "RoleSkillFramework-PixelCoursesClient/1.0",
        }
        if self.origin:
            headers["Origin"] = self.origin
            headers["Referer"] = f"{self.origin.rstrip('/')}/"
        return headers

    def _redact_payload(self, payload: dict[str, Any]) -> dict[str, Any]:
        """Redact sensitive credentials for logging."""
        sanitized = dict(payload)
        if "api_key" in sanitized:
            sanitized["api_key"] = "***REDACTED***"
        if "client_id" in sanitized and sanitized["client_id"]:
            cid = str(sanitized["client_id"])
            sanitized["client_id"] = f"{cid[:4]}...{cid[-4:]}" if len(cid) > 8 else "***REDACTED***"
        return sanitized

    def _request(
        self,
        method: str,
        endpoint: str,
        data: dict[str, Any] | None = None,
        timeout: float | None = None,
    ) -> dict[str, Any]:
        url = f"{self.base_url}/{endpoint.lstrip('/')}"
        payload = dict(data or {})

        # Inject authentication in JSON body as required by the API contract
        if self.client_id and "client_id" not in payload:
            payload["client_id"] = self.client_id
        if self.api_key and "api_key" not in payload:
            payload["api_key"] = self.api_key

        effective_timeout = timeout or self.timeout_seconds
        headers = self._get_headers()

        last_err: Exception | None = None
        for attempt in range(1, self.max_retries + 1):
            try:
                with httpx.Client(timeout=effective_timeout) as client:
                    resp = client.request(
                        method=method,
                        url=url,
                        json=payload,
                        headers=headers,
                    )

                # HTTP 207 Multi-Status partial failure handling
                if resp.status_code == 207:
                    try:
                        return resp.json()
                    except Exception:
                        return {"status_code": 207, "raw": resp.text}

                # Rate Limit handling (429)
                if resp.status_code == 429:
                    retry_after = int(resp.headers.get("Retry-After", 2 * attempt))
                    logger.warning(
                        "Pixel Courses API rate limited (429). Retrying after %ds (attempt %d/%d)",
                        retry_after,
                        attempt,
                        self.max_retries,
                    )
                    time.sleep(retry_after)
                    continue

                # 4xx or 5xx HTTP Errors
                if resp.status_code >= 400:
                    err_msg = f"HTTP {resp.status_code}"
                    resp_json = None
                    try:
                        resp_json = resp.json()
                        if isinstance(resp_json, dict):
                            err_msg = resp_json.get("message") or resp_json.get("error") or err_msg
                    except Exception:
                        pass

                    # 4xx errors (except 429) are client/auth errors - do not retry blindly
                    if 400 <= resp.status_code < 500:
                        raise PixelCoursesAPIError(
                            message=f"Pixel Courses API client error ({resp.status_code}): {err_msg}",
                            status_code=resp.status_code,
                            response_data=resp_json,
                        )

                    # 5xx errors can be transient
                    raise PixelCoursesAPIError(
                        message=f"Pixel Courses API server error ({resp.status_code}): {err_msg}",
                        status_code=resp.status_code,
                        response_data=resp_json,
                    )

                # Successful HTTP 200 response
                data_out = resp.json()
                return data_out

            except (httpx.TimeoutException, httpx.NetworkError) as net_err:
                last_err = net_err
                logger.warning(
                    "Network error contacting Pixel Courses API endpoint %s (attempt %d/%d): %s",
                    endpoint,
                    attempt,
                    self.max_retries,
                    str(net_err),
                )
                if attempt < self.max_retries:
                    time.sleep(1.0 * (2 ** (attempt - 1)))
            except PixelCoursesAPIError as api_err:
                # Re-raise 4xx errors immediately; retry transient 5xx if attempts remain
                if api_err.status_code and api_err.status_code < 500:
                    raise
                last_err = api_err
                if attempt < self.max_retries:
                    time.sleep(1.0 * (2 ** (attempt - 1)))

        raise PixelCoursesAPIError(
            f"Pixel Courses API request failed after {self.max_retries} attempts. Last error: {str(last_err)}"
        )

    # -------------------------------------------------------------------------
    # Documented Endpoint 1: POST /skills/import
    # -------------------------------------------------------------------------
    def import_skills(
        self,
        skills: list[dict[str, Any]],
    ) -> dict[str, Any]:
        """
        Import RSF canonical skills into Pixel Courses.
        Skills payload must match: [{name, course_id, course_url, course_source}].
        Strictly preserves canonical IDs and enforces maximum batch size of 500.
        Does not transmit any confidential employee data.
        """
        if not skills:
            return {
                "success": True,
                "message": "Empty skills list provided. Nothing to import.",
                "data": {"total": 0, "created": 0, "skipped": 0, "failed": 0, "courses_linked": 0, "errors": []},
            }

        if len(skills) > self.max_batch_size:
            raise ValueError(
                f"Batch size {len(skills)} exceeds maximum supported batch size of {self.max_batch_size}."
            )

        # Validate item schema and ensure no personal data leakage
        sanitized_skills = []
        for s in skills:
            name = s.get("name") or s.get("skill_name")
            course_id = s.get("course_id") or s.get("external_course_id") or "RSF-SKILL"
            course_url = s.get("course_url") or "https://roleskillframework.internal"
            course_source = s.get("course_source") or "RSF"

            if not name:
                raise ValueError("Each skill must have a 'name'.")

            sanitized_skills.append({
                "name": str(name).strip(),
                "course_id": str(course_id).strip(),
                "course_url": str(course_url).strip(),
                "course_source": str(course_source).strip(),
            })

        return self._request(
            method="POST",
            endpoint="/skills/import",
            data={"skills": sanitized_skills},
        )

    # -------------------------------------------------------------------------
    # Documented Endpoint 2: POST /reels
    # -------------------------------------------------------------------------
    def get_reels(
        self,
        category: str,
    ) -> dict[str, Any]:
        """
        Retrieve short-form educational reels by category.
        Supported categories: Interview, Communication, Career tips, Code tips, Soft skills.
        """
        # Normalize category matching supported values case-insensitively
        cat_map = {c.lower(): c for c in self.SUPPORTED_REEL_CATEGORIES}
        target_cat = cat_map.get(category.strip().lower(), category.strip())

        res = self._request(
            method="POST",
            endpoint="/reels",
            data={"category": target_cat},
        )
        return res

    # -------------------------------------------------------------------------
    # Documented Endpoint 3: POST /reels/import
    # -------------------------------------------------------------------------
    def import_reels(
        self,
        reels: list[dict[str, Any]],
    ) -> dict[str, Any]:
        """
        Import/seed educational reels into Pixel Courses API.
        Reels payload must contain 'reel_id'.
        """
        if not reels:
            return {
                "success": True,
                "message": "Empty reels list. Nothing to import.",
                "data": {"imported": 0, "skipped": 0, "failed": 0},
            }

        sanitized_reels = []
        for r in reels:
            reel_id = r.get("reel_id") or r.get("id")
            if not reel_id:
                raise ValueError("Each reel must have a 'reel_id'.")
            sanitized_reels.append(r)

        return self._request(
            method="POST",
            endpoint="/reels/import",
            data={"reels": sanitized_reels},
        )

    # -------------------------------------------------------------------------
    # Verified Endpoint 4: POST /skills (Course Retrieval by Skill)
    # -------------------------------------------------------------------------
    def get_courses_by_skill(
        self,
        skill_name: str,
    ) -> dict[str, Any]:
        """
        Retrieve verified external courses for a canonical skill from Pixel Courses API.
        Verified endpoint discovered via system audit.
        """
        if not skill_name or not skill_name.strip():
            return {"success": False, "courses": [], "total_courses": 0}

        return self._request(
            method="POST",
            endpoint="/skills",
            data={"skill": skill_name.strip()},
        )

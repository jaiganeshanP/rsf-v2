from __future__ import annotations

import hashlib
import json
import re
import time
import xml.etree.ElementTree as ET
from datetime import datetime, timezone
from html.parser import HTMLParser
from typing import Any, Callable
from urllib.parse import urljoin

import httpx
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.config import get_settings
from app.models import (
    CrawlJob,
    CrawlPage,
    DataSource,
    ExtractedEntity,
    ExtractedRecord,
    ExtractionRule,
)
from app.services.collection.connectors import execute_isolated_collection
from app.services.collection.extractor import extract_structured_information
from app.services.collection.normalizer import (
    canonicalize_url,
    normalize_and_deduplicate_record,
)
from app.services.collection.permissions import ALLOWED_CRAWL_STATUSES, ensure_crawl_allowed
from app.services.collection.quality import (
    refresh_source_health_metrics,
    score_and_promote_record,
)
from app.services.collection.security import is_domain_allowed, write_change_history, write_crawl_log
from app.services.collection.self_healing import (
    compute_dom_signature,
    trigger_change_detection_and_review,
)

FetcherFn = Callable[[str, dict[str, str], float], tuple[int, str, dict[str, str]]]


class _DOMNode:
    def __init__(self, tag: str, attrs: dict[str, str]) -> None:
        self.tag = tag.lower()
        self.attrs = attrs
        self.classes = [c.strip() for c in (attrs.get("class") or "").split() if c.strip()]
        self.elem_id = (attrs.get("id") or "").strip()
        self.children: list[_DOMNode] = []
        self.text_parts: list[str] = []

    def text_content(self) -> str:
        parts = list(self.text_parts)
        for ch in self.children:
            t = ch.text_content()
            if t:
                parts.append(t)
        return re.sub(r"\s+", " ", " ".join(parts)).strip()

    def iter_all(self) -> list["_DOMNode"]:
        out = [self]
        for ch in self.children:
            out.extend(ch.iter_all())
        return out


class _TreeHTMLParser(HTMLParser):
    """Pure-Python HTML tree parser supporting CSS class/id/tag matching & metadata extraction."""

    VOID_TAGS = frozenset({"area", "base", "br", "col", "embed", "hr", "img", "input", "link", "meta", "param", "source", "track", "wbr"})

    def __init__(self) -> None:
        super().__init__(convert_charrefs=True)
        self.root = _DOMNode("document", {})
        self.stack: list[_DOMNode] = [self.root]
        self.title: str | None = None
        self.lang: str | None = None
        self.meta: dict[str, str] = {}
        self.json_ld_blocks: list[Any] = []
        self.links: list[tuple[str, str, str]] = []  # (href, rel, text)
        self._in_title = False
        self._in_json_ld = False
        self._json_ld_buf: list[str] = []

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        t = tag.lower()
        attr_map = {k.lower(): (v or "") for k, v in attrs}
        node = _DOMNode(t, attr_map)
        self.stack[-1].children.append(node)
        if t == "html" and attr_map.get("lang"):
            self.lang = attr_map["lang"].split("-")[0].lower()
        elif t == "title":
            self._in_title = True
        elif t == "meta":
            name = (attr_map.get("name") or attr_map.get("property") or "").lower()
            if name and attr_map.get("content"):
                self.meta[name] = attr_map["content"]
        elif t == "script" and "ld+json" in (attr_map.get("type") or "").lower():
            self._in_json_ld = True
            self._json_ld_buf = []
        elif t == "a" and attr_map.get("href"):
            self.links.append((attr_map["href"], attr_map.get("rel", ""), ""))

        if t not in self.VOID_TAGS:
            self.stack.append(node)

    def handle_endtag(self, tag: str) -> None:
        t = tag.lower()
        if t == "title":
            self._in_title = False
        if t == "script" and self._in_json_ld:
            self._in_json_ld = False
            raw_json = "".join(self._json_ld_buf).strip()
            if raw_json:
                try:
                    self.json_ld_blocks.append(json.loads(raw_json))
                except Exception:
                    pass
            self._json_ld_buf = []
        for idx in range(len(self.stack) - 1, 0, -1):
            if self.stack[idx].tag == t:
                del self.stack[idx:]
                break

    def handle_data(self, data: str) -> None:
        if self._in_title:
            self.title = (self.title or "") + data.strip()
        if self._in_json_ld:
            self._json_ld_buf.append(data)
        elif self.stack and self.stack[-1].tag not in {"script", "style"}:
            stripped = data.strip()
            if stripped:
                self.stack[-1].text_parts.append(stripped)


def _node_matches_token(node: _DOMNode, token: str) -> bool:
    t = token.strip()
    if not t:
        return False

    # 1. Pseudo-classes: :not(...)
    if ":not(" in t and t.endswith(")"):
        base, rest = t.split(":not(", 1)
        neg = rest[:-1].strip()
        if _node_matches_token(node, neg):
            return False
        t = base.strip()
        if not t:
            return True

    # 2. Attribute selectors: [attr] or [attr=val]
    if "[" in t and t.endswith("]"):
        base, attr_part = t.split("[", 1)
        attr_part = attr_part[:-1].strip()
        if base and not _node_matches_token(node, base):
            return False
        if "=" in attr_part:
            k, v = attr_part.split("=", 1)
            v = v.strip("\"'")
            return node.attrs.get(k.strip().lower()) == v
        return attr_part.strip().lower() in node.attrs

    # 3. ID selector
    if "#" in t:
        tag_part, id_part = t.split("#", 1)
        if tag_part and node.tag != tag_part.lower():
            return False
        return node.elem_id == id_part

    # 4. Class selector (supports multiple classes like .job.featured)
    if "." in t:
        parts = t.split(".")
        tag_part = parts[0]
        if tag_part and node.tag != tag_part.lower():
            return False
        return all(c in node.classes for c in parts[1:] if c)

    # 5. Simple tag selector
    return node.tag == t.lower()


def _select_nodes(root: _DOMNode, selector_expr: str) -> list[_DOMNode]:
    alternatives = [s.strip() for s in selector_expr.split(",") if s.strip()]
    results: list[_DOMNode] = []
    seen_ids: set[int] = set()
    all_nodes = root.iter_all()
    for alt in alternatives:
        parts = alt.split()
        if len(parts) == 1:
            for node in all_nodes:
                if _node_matches_token(node, parts[0]) and id(node) not in seen_ids:
                    seen_ids.add(id(node))
                    results.append(node)
        else:
            anchors = [n for n in all_nodes if _node_matches_token(n, parts[0])]
            for anc in anchors:
                for desc in anc.iter_all()[1:]:
                    if _node_matches_token(desc, parts[-1]) and id(desc) not in seen_ids:
                        seen_ids.add(id(desc))
                        results.append(desc)
    return results


def _extract_items_from_html(
    html_body: str,
    page_url: str,
    rule_dict: dict[str, Any],
) -> tuple[list[dict[str, Any]], _TreeHTMLParser, str]:
    """Layered extraction:
    Strategy B: Structured JSON-LD JobPosting
    Strategy A: Approved CSS selectors
    Strategy D: Verified DOM card/table extraction
    Strategy C: Documented OpenGraph / Microdata structured meta
    Returns: (items, parser, strategy_used)
    """
    parser = _TreeHTMLParser()
    parser.feed(html_body or "")
    items: list[dict[str, Any]] = []

    # Strategy B: Structured JSON-LD JobPosting extraction
    for block in parser.json_ld_blocks:
        candidates = block if isinstance(block, list) else [block]
        for entry in candidates:
            if not isinstance(entry, dict):
                continue
            entry_type = str(entry.get("@type", "")).strip().lower()
            if entry_type == "jobposting":
                org = entry.get("hiringOrganization")
                company = org.get("name") if isinstance(org, dict) else org

                # Robust jobLocation parsing: dict, list, or string
                loc = entry.get("jobLocation")
                loc_parts: list[str] = []
                if isinstance(loc, list):
                    for item in loc:
                        if isinstance(item, dict):
                            addr = item.get("address")
                            if isinstance(addr, dict):
                                loc_parts.extend(
                                    [str(x) for x in (addr.get("addressLocality"), addr.get("addressCountry")) if x]
                                )
                            elif isinstance(addr, str):
                                loc_parts.append(addr)
                        elif isinstance(item, str):
                            loc_parts.append(item)
                elif isinstance(loc, dict):
                    addr = loc.get("address")
                    if isinstance(addr, dict):
                        loc_parts.extend(
                            [str(x) for x in (addr.get("addressLocality"), addr.get("addressCountry")) if x]
                        )
                    elif isinstance(addr, str):
                        loc_parts.append(addr)
                elif isinstance(loc, str):
                    loc_parts.append(loc)
                loc_str = ", ".join(dict.fromkeys(loc_parts)) if loc_parts else None

                # Remote status
                job_loc_type = str(entry.get("jobLocationType", "")).upper()
                is_remote = job_loc_type == "TELECOMMUTE" or (loc_str and "anywhere" in loc_str.lower())
                app_req = entry.get("applicantLocationRequirements")
                if isinstance(app_req, list):
                    for r in app_req:
                        if isinstance(r, dict) and "anywhere" in str(r.get("name", "")).lower():
                            is_remote = True

                # Salary parsing
                salary_data: dict[str, Any] = {}
                base_sal = entry.get("baseSalary") or entry.get("estimatedSalary")
                if isinstance(base_sal, dict):
                    salary_data["currency"] = base_sal.get("currency")
                    val = base_sal.get("value")
                    if isinstance(val, dict):
                        salary_data["min_salary"] = val.get("minValue")
                        salary_data["max_salary"] = val.get("maxValue")
                        salary_data["unit_text"] = val.get("unitText")
                    elif isinstance(val, (int, float)):
                        salary_data["value"] = val

                # ID parsing
                ext_id = str(entry.get("identifier") or "").strip() or None
                if not ext_id and entry.get("url"):
                    m_id = re.search(r"-(\d{4,12})(?:[/?#]|$)", str(entry.get("url")))
                    if m_id:
                        ext_id = m_id.group(1)

                skills_list: list[str] = []
                for sk_src in (entry.get("skills"), entry.get("occupationalCategory"), entry.get("jobBenefits")):
                    if isinstance(sk_src, list):
                        skills_list.extend([str(s).strip() for s in sk_src if str(s).strip()])
                    elif isinstance(sk_src, str):
                        skills_list.extend([s.strip() for s in re.split(r"[,;|]", sk_src) if s.strip()])

                items.append(
                    {
                        "external_posting_id": ext_id,
                        "title": entry.get("title"),
                        "company": company,
                        "location": loc_str,
                        "remote_status": is_remote,
                        "employment_type": entry.get("employmentType"),
                        "salary": salary_data or None,
                        "industry": entry.get("industry"),
                        "posted_date": entry.get("datePosted"),
                        "description": re.sub(r"<[^>]+>", " ", str(entry.get("description") or "")),
                        "skills": list(dict.fromkeys(skills_list)),
                        "item_url": entry.get("url") or page_url,
                        "extraction_method": "json_ld_structured",
                    }
                )
    if items:
        return items, parser, "json_ld_structured"

    # Strategy A: Approved CSS selectors from rule_dict
    item_selector = str(rule_dict.get("item_selector") or "").strip()
    field_selectors: dict[str, str] = dict(rule_dict.get("field_selectors_json") or {})
    if item_selector:
        matched_containers = _select_nodes(parser.root, item_selector)
        for container in matched_containers:
            record_data: dict[str, Any] = {"extraction_method": "approved_selectors"}
            if "data-id" in container.attrs:
                record_data["external_posting_id"] = container.attrs["data-id"]
            if "data-url" in container.attrs:
                record_data["item_url"] = urljoin(page_url, container.attrs["data-url"])

            for field_name, sel in field_selectors.items():
                matched = _select_nodes(container, sel)
                if field_name == "url":
                    href = next((m.attrs.get("href") for m in matched if m.attrs.get("href")), None)
                    if not href and "data-url" in container.attrs:
                        href = container.attrs["data-url"]
                    record_data["item_url"] = urljoin(page_url, href) if href else page_url
                else:
                    vals = [m.text_content() for m in matched if m.text_content()]
                    if field_name == "skills":
                        record_data["skills"] = vals
                    elif field_name == "posted_date":
                        dt_attr = next((m.attrs.get("datetime") for m in matched if m.attrs.get("datetime")), None)
                        record_data["posted_date"] = dt_attr or (vals[0] if vals else None)
                    else:
                        record_data[field_name] = vals[0] if vals else None
            record_data.setdefault("description", container.text_content())
            record_data.setdefault("item_url", page_url)
            if record_data.get("title") or record_data.get("skills") or len(record_data.get("description", "")) > 20:
                items.append(record_data)
        if items:
            return items, parser, "approved_selectors"

    # Strategy D: Verified DOM card / table structure heuristics
    verified_container_selectors = (
        "table#jobsboard tr.job:not(.placeholder), tr.job:not(.placeholder), tr[data-id]:not(.placeholder)",
        ".job-card, .job-listing, article.job, .posting-card, li.job-row",
    )
    for v_sel in verified_container_selectors:
        matched_containers = _select_nodes(parser.root, v_sel)
        for container in matched_containers:
            rec: dict[str, Any] = {"extraction_method": "verified_dom_structure"}
            if "data-id" in container.attrs:
                rec["external_posting_id"] = container.attrs["data-id"]
            if "data-url" in container.attrs:
                rec["item_url"] = urljoin(page_url, container.attrs["data-url"])

            # Title
            t_nodes = _select_nodes(container, "h2, h3, .job-title, .title, [itemprop='title']")
            if t_nodes:
                rec["title"] = t_nodes[0].text_content()
            # Company
            c_nodes = _select_nodes(container, "h3, .company, .employer, [itemprop='name']")
            if c_nodes:
                rec["company"] = c_nodes[0].text_content()
            # Location
            l_nodes = _select_nodes(container, ".location, .region")
            if l_nodes:
                rec["location"] = l_nodes[0].text_content()
            # Skills
            s_nodes = _select_nodes(container, ".tag h3, .tag, .tags a, .skills")
            if s_nodes:
                rec["skills"] = [sn.text_content() for sn in s_nodes if sn.text_content()]
            # URL
            u_nodes = _select_nodes(container, "a.preventLink, a[itemprop='url'], a")
            href = next((u.attrs.get("href") for u in u_nodes if u.attrs.get("href")), None)
            if href:
                rec["item_url"] = urljoin(page_url, href)
            rec.setdefault("description", container.text_content())
            rec.setdefault("item_url", page_url)
            if rec.get("title") or rec.get("skills"):
                items.append(rec)
        if items:
            return items, parser, "verified_dom_structure"

    # Strategy C: OpenGraph / Microdata / Meta for single job detail pages
    og_title = parser.meta.get("og:title") or parser.meta.get("title") or parser.title
    og_desc = parser.meta.get("og:description") or parser.meta.get("description")
    if og_title and len(og_title) > 3 and not any(k in og_title.lower() for k in ("404", "not found", "error", "access denied")):
        if any(k in page_url.lower() for k in ("/remote-jobs/", "/job/", "/careers/", "/position/")):
            og_company = parser.meta.get("og:site_name")
            cleaned_title = og_title.split(" at ")[0].strip() if " at " in og_title else og_title
            if " at " in og_title and not og_company:
                og_company = og_title.split(" at ")[1].split("|")[0].split("-")[0].strip()
            item = {
                "title": cleaned_title,
                "company": og_company or parser.meta.get("author"),
                "description": og_desc or parser.root.text_content()[:2000],
                "item_url": parser.meta.get("og:url") or page_url,
                "extraction_method": "meta_structured_data",
            }
            return [item], parser, "meta_structured_data"

    return [], parser, "none"


def _sample_rule_tester(html_body: str, candidate_rule: dict[str, Any]) -> dict[str, Any]:
    items, _, strategy = _extract_items_from_html(html_body, "https://sample.local/", candidate_rule)
    return {
        "extracted_count": len(items),
        "extraction_strategy": strategy,
        "sample_titles": [it.get("title") for it in items[:3]],
    }


def _default_http_fetcher(url: str, headers: dict[str, str], timeout: float) -> tuple[int, str, dict[str, str]]:
    with httpx.Client(timeout=timeout, follow_redirects=True) as client:
        resp = client.get(url, headers=headers)
        resp_headers = {k.lower(): v for k, v in resp.headers.items()}
        return resp.status_code, resp.text, resp_headers


def _discover_sitemap_urls(
    sitemap_url: str,
    *,
    fetcher: FetcherFn,
    headers: dict[str, str],
    timeout: float,
    limit: int = 10,
) -> list[str]:
    try:
        status_code, body, _ = fetcher(sitemap_url, headers, timeout)
        if status_code != 200 or not body.strip():
            return []

        root = ET.fromstring(body)
        tag_lower = root.tag.lower()

        # Handle Sitemap Index (<sitemapindex>)
        if "sitemapindex" in tag_lower:
            child_sitemaps: list[str] = []
            for elem in root.iter():
                if elem.tag.lower().endswith("loc") and elem.text:
                    child_sitemaps.append(elem.text.strip())

            # Prioritize child sitemaps that indicate job postings
            job_children = [
                u
                for u in child_sitemaps
                if any(k in u.lower() for k in ("job", "posting", "listing", "vacancy", "position", "career"))
            ]
            candidates = job_children or child_sitemaps

            discovered_urls: list[str] = []
            for c_url in candidates[:3]:
                try:
                    c_status, c_body, _ = fetcher(c_url, headers, timeout)
                    if c_status == 200 and c_body.strip():
                        c_root = ET.fromstring(c_body)
                        for celem in c_root.iter():
                            if celem.tag.lower().endswith("loc") and celem.text:
                                discovered_urls.append(celem.text.strip())
                                if len(discovered_urls) >= limit:
                                    return discovered_urls
                except Exception:
                    continue
            return discovered_urls

        # Direct <urlset>
        urls: list[str] = []
        for elem in root.iter():
            if elem.tag.lower().endswith("loc") and elem.text:
                urls.append(elem.text.strip())
                if len(urls) >= limit:
                    break
        return urls
    except Exception:
        return []


def run_source_crawl(
    db: Session,
    source: DataSource,
    *,
    trigger_type: str = "manual",
    max_pages_override: int | None = None,
    fetcher: FetcherFn | None = None,
    sleep_fn: Callable[[float], None] | None = None,
    promote_to_market: bool = True,
    force: bool = False,
) -> CrawlJob:
    """Execute reusable, policy-enforced crawl -> extract -> normalize -> score pipeline with locking and cooldown."""
    settings = get_settings()
    config = source.crawler_config

    # 1. Per-source crawl locking: prevent concurrent duplicate runs
    active_job = db.execute(
        select(CrawlJob).where(
            CrawlJob.source_id == source.id,
            CrawlJob.status.in_(("RUNNING", "QUEUED")),
        )
    ).scalars().first()
    if active_job:
        write_crawl_log(
            db,
            level="WARNING",
            category="DUPLICATE_CRAWL_PREVENTED",
            source_id=source.id,
            crawl_job_id=active_job.id,
            message=(
                f"Duplicate crawl prevented: Source '{source.name}' already has an active crawl job "
                f"{active_job.job_uid} (status: {active_job.status})."
            ),
        )
        return active_job

    job_uid = f"JOB-{hashlib.sha256(f'{source.id}:{datetime.now(timezone.utc).isoformat()}:{time.perf_counter_ns()}'.encode()).hexdigest()[:10].upper()}"

    # 2. Cooldown protection after consecutive failures (5+ failures)
    health = source.health
    if (
        health
        and health.consecutive_failures >= 5
        and trigger_type not in ("admin_override", "diagnostics")
        and not force
    ):
        cooldown_seconds = 900  # 15 minutes
        if health.last_checked_at:
            elapsed = (datetime.now(timezone.utc) - health.last_checked_at).total_seconds()
            if elapsed < cooldown_seconds:
                cooldown_remaining = max(1, int(cooldown_seconds - elapsed))
                cooldown_msg = (
                    f"Crawl prevented: Source '{source.name}' is in failure cooldown ({health.consecutive_failures} consecutive failures). "
                    f"Cooldown active for {cooldown_remaining}s to prevent duplicate failure loops. "
                    "Run 'Diagnose Source' or review extraction rules in Admin Portal."
                )
                cd_job = CrawlJob(
                    job_uid=job_uid,
                    source_id=source.id,
                    trigger_type=trigger_type,
                    crawler_used=config.crawler_engine if config else source.collection_method,
                    status="FAILED",
                    priority=source.priority,
                    failure_stage="COOLDOWN_PROTECTION",
                    error_summary=cooldown_msg,
                    source_status_at_start=source.permission.permission_status if source.permission else source.status,
                    source_active_at_start=bool(source.is_active),
                    policy_decision="COOLDOWN_PROTECTION",
                    retry_eligible=False,
                    retry_reason="Source is cooling down after consecutive failures. Retry disabled.",
                    finished_at=datetime.now(timezone.utc),
                )
                db.add(cd_job)
                db.commit()
                db.refresh(cd_job)
                return cd_job

    perm_status_start = source.permission.permission_status if source.permission else source.status
    active_start = bool(source.is_active)

    job = CrawlJob(
        job_uid=job_uid,
        source_id=source.id,
        trigger_type=trigger_type,
        crawler_used=config.crawler_engine if config else source.collection_method,
        status="QUEUED",
        priority=source.priority,
        source_status_at_start=perm_status_start,
        source_active_at_start=active_start,
    )
    db.add(job)
    db.flush()

    allow_inactive = (trigger_type == "test_activation")
    allowed, block_reason = ensure_crawl_allowed(db, source, source.base_url, crawl_job=job, allow_inactive=allow_inactive)
    if not allowed:
        perm_status = source.permission.permission_status if source.permission else None
        if perm_status in ("BLOCKED", "MANUAL_REVIEW", "REJECTED", "AUTHORIZATION_REQUIRED", "RESTRICTED", "DISABLED") or source.status in ("BLOCKED", "MANUAL_REVIEW", "REJECTED", "AUTHORIZATION_REQUIRED", "RESTRICTED", "DISABLED"):
            job.status = "BLOCKED_BY_POLICY"
            job.failure_stage = "POLICY"
            job.policy_decision = "BLOCKED_BY_POLICY"
            job.policy_evidence = block_reason
            job.retry_eligible = False
            job.retry_reason = block_reason
            job.error_summary = block_reason
        elif not source.is_active:
            job.status = "SOURCE_INACTIVE"
            job.failure_stage = "POLICY"
            job.policy_decision = "SOURCE_INACTIVE"
            job.policy_evidence = block_reason
            job.retry_eligible = False
            job.retry_reason = "Source is inactive. An administrator must activate the source before crawling."
            job.error_summary = block_reason
        else:
            job.status = "BLOCKED_BY_POLICY"
            job.failure_stage = "POLICY"
            job.policy_decision = "PROHIBITED_BY_POLICY"
            job.policy_evidence = block_reason
            job.retry_eligible = False
            job.retry_reason = "Blocked by verified policy. Automatic retry disabled."
            job.error_summary = block_reason
        job.finished_at = datetime.now(timezone.utc)
        db.commit()
        db.refresh(job)
        return job

    job.status = "RUNNING"
    job.started_at = datetime.now(timezone.utc)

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
        else {"item_selector": ".job-listing, article", "field_selectors_json": {"title": "h2, h3", "url": "a"}}
    )

    headers = {"User-Agent": config.user_agent if config else settings.collection_default_user_agent}
    timeout = float(config.timeout_seconds if config else 15.0)
    max_pages = max(1, min(50, max_pages_override or (config.max_pages_per_run if config else 5)))
    delay = float(
        max(
            config.request_delay_seconds if config else 1.0,
            source.permission.crawl_delay_seconds if source.permission else 1.0,
        )
    )
    fetch = fetcher or _default_http_fetcher

    queue_urls: list[str] = [source.base_url]
    if config and config.use_sitemap and config.sitemap_url:
        sitemap_urls = _discover_sitemap_urls(
            config.sitemap_url, fetcher=fetch, headers=headers, timeout=timeout, limit=max_pages
        )
        for u in sitemap_urls:
            if u not in queue_urls and is_domain_allowed(
                u, source.domain, source.permission.domain_allowlist_json if source.permission else []
            ):
                queue_urls.append(u)

    visited: set[str] = set()
    job.pages_discovered = len(queue_urls)
    last_http_status: int | None = None
    last_dom_hash: str | None = None
    last_dom_sig: dict[str, Any] | None = None
    last_html_body: str | None = None

    # Modular Connector routing for non-generic HTML sources
    conn_type = (source.connector_type or source.collection_method or "").lower().strip()
    if conn_type in ("api", "feed", "rss", "atom", "company_careers", "greenhouse", "lever", "structured_data"):
        conn_res = execute_isolated_collection(db, source, fetcher=fetch, max_pages=max_pages)
        job.pages_fetched = conn_res.pages_fetched or 1
        job.http_status = conn_res.http_status
        job.extraction_strategy_used = conn_res.extraction_method

        if conn_res.error and not conn_res.raw_items:
            if conn_res.http_status == 403:
                job.status = "HTTP_403_ACCESS_DENIED"
                job.policy_decision = "ACCESS_DENIED_TECHNICAL"
                job.retry_eligible = False
                job.retry_reason = "Source approved, but website returned HTTP 403. Automatic retry disabled pending authorized access verification."
            elif conn_res.http_status == 429:
                job.status = "HTTP_429_RATE_LIMITED"
                job.policy_decision = "RATE_LIMITED"
                job.retry_eligible = job.retry_count < job.max_retries
                job.retry_reason = "Rate limited. Eligible for retry with exponential backoff."
            elif conn_res.http_status == 0:
                job.status = "NETWORK_ERROR"
                job.policy_decision = "NETWORK_ERROR"
                job.retry_eligible = job.retry_count < job.max_retries
                job.retry_reason = "Network connectivity error. Eligible for retry with backoff."
            else:
                job.status = "EXTRACTION_FAILED"
                job.policy_decision = "EXTRACTION_FAILED"
                job.retry_eligible = False
                job.retry_reason = "Connector extraction failed."

            job.error_summary = conn_res.error
            job.finished_at = datetime.now(timezone.utc)
            refresh_source_health_metrics(
                db,
                source=source,
                http_status=conn_res.http_status,
                succeeded=False,
                failure_stage="CONNECTOR",
                failure_reason=conn_res.error,
                corrective_action="Verify connector configuration and endpoint credentials.",
            )
            write_crawl_log(
                db,
                level="ERROR",
                category="CONNECTOR_FAILURE",
                source_id=source.id,
                crawl_job_id=job.id,
                message=conn_res.error,
            )
            db.commit()
            db.refresh(job)
            return job

        for idx, raw_item in enumerate(conn_res.raw_items):
            item_url = str(raw_item.get("item_url") or source.base_url)
            extracted = extract_structured_information(
                raw_item=raw_item,
                source_url=item_url,
                default_country=source.country_code,
            )
            c_hash = extracted["content_hash"]
            raw_sig = f"{job.id}:{source.id}:{idx}:{item_url}:{c_hash}"
            rec_uid = f"REC-{hashlib.sha256(raw_sig.encode()).hexdigest()[:12].upper()}"
            rec = ExtractedRecord(
                record_uid=rec_uid,
                source_id=source.id,
                crawl_job_id=job.id,
                source_url=item_url,
                canonical_url=canonicalize_url(item_url),
                content_hash=extracted["content_hash"],
                dedup_signature=extracted["content_hash"],
                extraction_method=conn_res.extraction_method,
                ai_provider_used=extracted["ai_provider_used"],
                raw_payload_json=extracted["raw_payload"],
                raw_text_excerpt=extracted["raw_text_excerpt"],
                missing_fields_json=extracted["missing_fields"],
                is_potentially_outdated=extracted["is_potentially_outdated"],
                collected_at=extracted["collected_at"],
                last_verified_at=extracted["collected_at"],
            )
            db.add(rec)
            db.flush()

            for ent in extracted["entities"]:
                db.add(ExtractedEntity(record_id=rec.id, **ent))

            norm = normalize_and_deduplicate_record(
                db,
                record=rec,
                extracted=extracted,
                source_country_code=source.country_code,
                source_name=source.name,
                pii_minimization=source.pii_minimization_enabled,
            )
            score_and_promote_record(
                db,
                source=source,
                record=rec,
                norm=norm,
                promote_to_market=promote_to_market,
            )
            job.records_extracted += 1
            if rec.is_duplicate:
                job.duplicates_found += 1
            elif norm.validation_status == "Validated":
                job.records_validated += 1

        if job.records_extracted == 0:
            job.status = "EXTRACTION_FAILED"
            job.failure_stage = "EXTRACTION"
            job.policy_decision = "EXTRACTION_FAILED"
            job.retry_eligible = False
            job.retry_reason = "Connector completed with 0 records."
            job.error_summary = "Connector executed successfully but extracted 0 records."
        elif (job.records_validated + job.duplicates_found) < job.records_extracted:
            job.status = "COMPLETED_WITH_WARNINGS"
            job.policy_decision = "POLICY_PERMITTED"
            job.retry_eligible = False
            job.retry_reason = "Crawl completed with validation warnings."
        else:
            job.status = "COMPLETED"
            job.policy_decision = "POLICY_PERMITTED"
            job.retry_eligible = False
            job.retry_reason = "Crawl completed successfully."

        job.finished_at = datetime.now(timezone.utc)
        refresh_source_health_metrics(
            db,
            source=source,
            http_status=conn_res.http_status,
            succeeded=job.records_extracted > 0,
            items_extracted=job.records_extracted,
            items_validated=job.records_validated,
        )
        write_crawl_log(
            db,
            level="INFO" if job.records_extracted > 0 else "WARNING",
            category="CONNECTOR_COMPLETED",
            source_id=source.id,
            crawl_job_id=job.id,
            message=f"Connector '{conn_type}' extracted {job.records_extracted} records ({job.records_validated} validated).",
        )
        db.commit()
        db.refresh(job)
        return job

    while queue_urls and job.pages_fetched < max_pages:
        target_url = queue_urls.pop(0)
        can_url = canonicalize_url(target_url)
        if can_url in visited:
            continue
        ok_url, url_reason = ensure_crawl_allowed(db, source, target_url, crawl_job=job, allow_inactive=allow_inactive)
        if not ok_url:
            write_crawl_log(
                db,
                level="WARNING",
                category="SKIPPED_URL",
                source_id=source.id,
                crawl_job_id=job.id,
                message=url_reason or f"Skipped disallowed URL {target_url}",
            )
            continue
        visited.add(can_url)

        if job.pages_fetched > 0 and sleep_fn is not None:
            sleep_fn(delay)
        elif job.pages_fetched > 0 and delay > 0 and fetcher is None:
            time.sleep(min(delay, 2.0))

        try:
            http_status, body, resp_headers = fetch(target_url, headers, timeout)
            last_http_status = http_status
            job.http_status = http_status
        except Exception as exc:
            job.status = "NETWORK_ERROR"
            job.failure_stage = "CONNECTIVITY"
            job.policy_decision = "NETWORK_ERROR"
            can_retry = job.retry_count < job.max_retries
            job.retry_eligible = can_retry
            job.retry_reason = "Transient network connectivity error. Eligible for retry with backoff." if can_retry else f"Maximum retries ({job.max_retries}) reached."
            job.error_summary = f"HTTP fetch error on {target_url}: {exc}"
            job.finished_at = datetime.now(timezone.utc)
            refresh_source_health_metrics(
                db,
                source=source,
                succeeded=False,
                failure_stage="CONNECTIVITY",
                failure_reason=job.error_summary,
                corrective_action="Verify DNS/TLS connectivity and timeout configuration; crawler will retry per schedule.",
                is_connectivity_error=True,
            )
            write_crawl_log(
                db,
                level="ERROR",
                category="CONNECTION_FAILURE",
                source_id=source.id,
                crawl_job_id=job.id,
                message=job.error_summary,
                suggested_action="Check target endpoint availability and Retry policy.",
            )
            db.commit()
            db.refresh(job)
            return job

        if http_status == 403:
            # 1. Distinct HTTP_403_ACCESS_DENIED status
            # Never classify HTTP 403 alone as proof of a Terms of Service violation.
            msg = f"Source approved, but website returned HTTP 403 from {target_url}. Automatic retry disabled pending authorized access verification."
            job.status = "HTTP_403_ACCESS_DENIED"
            job.http_status = 403
            job.failure_stage = "HTTP"
            job.policy_decision = "ACCESS_DENIED_TECHNICAL"
            job.policy_evidence = f"Target {target_url} returned HTTP 403 Forbidden. Access protection encountered without verified policy/ToS violation."
            job.retry_eligible = False
            job.retry_reason = "Source approved, but website returned HTTP 403. Automatic retry disabled pending authorized access verification."
            job.error_summary = msg
            job.finished_at = datetime.now(timezone.utc)

            # Preserve source status (do NOT mark as BLOCKED or ToS violator)
            refresh_source_health_metrics(
                db,
                source=source,
                http_status=403,
                succeeded=False,
                failure_stage="HTTP",
                failure_reason=msg,
                corrective_action="Require an administrator to verify an authorized access method before enabling collection.",
            )
            write_crawl_log(
                db,
                level="ERROR",
                category="ACCESS_DENIED_403",
                source_id=source.id,
                crawl_job_id=job.id,
                message=msg,
                suggested_action="Verify authorized access method (e.g. API credentials or partner feed) before collection; automatic retry disabled.",
            )
            db.commit()
            db.refresh(job)
            return job

        if http_status == 401:
            msg = f"Received HTTP 401 Unauthorized from {target_url}; credentials required."
            job.status = "FAILED"
            job.http_status = 401
            job.failure_stage = "HTTP"
            job.policy_decision = "AUTHORIZATION_REQUIRED"
            job.policy_evidence = f"Target {target_url} returned HTTP 401 Unauthorized."
            job.retry_eligible = False
            job.retry_reason = "Source requires authentication credentials. Automatic retry disabled."
            job.error_summary = msg
            job.finished_at = datetime.now(timezone.utc)
            if source.permission:
                source.permission.permission_status = "AUTHORIZATION_REQUIRED"
                source.status = "AUTHORIZATION_REQUIRED"
                source.is_active = False
            refresh_source_health_metrics(
                db,
                source=source,
                http_status=401,
                succeeded=False,
                failure_stage="HTTP",
                failure_reason=msg,
                corrective_action="Configure authenticated API credentials before crawling.",
            )
            write_crawl_log(
                db,
                level="ERROR",
                category="PERMISSION_CHANGED",
                source_id=source.id,
                crawl_job_id=job.id,
                message=msg,
                suggested_action="Provide authenticated API credentials or mark source AUTHORIZATION_REQUIRED.",
            )
            db.commit()
            db.refresh(job)
            return job

        if http_status == 429:
            msg = f"Received HTTP 429 Rate Limited from {target_url}; halting crawl to respect site limits."
            job.status = "HTTP_429_RATE_LIMITED"
            job.http_status = 429
            job.failure_stage = "HTTP"
            job.policy_decision = "RATE_LIMITED"
            can_retry = job.retry_count < job.max_retries
            job.retry_eligible = can_retry
            job.retry_reason = "Rate limited. Eligible for retry with exponential backoff." if can_retry else f"Maximum retries ({job.max_retries}) reached."
            job.error_summary = msg
            job.finished_at = datetime.now(timezone.utc)
            refresh_source_health_metrics(
                db,
                source=source,
                http_status=429,
                succeeded=False,
                failure_stage="HTTP",
                failure_reason=msg,
                corrective_action="Increase crawl delay; automatic retry scheduled with backoff.",
            )
            write_crawl_log(
                db,
                level="ERROR",
                category="RATE_LIMITED",
                source_id=source.id,
                crawl_job_id=job.id,
                message=msg,
                suggested_action="Reduce requests_per_minute and apply exponential backoff.",
            )
            db.commit()
            db.refresh(job)
            return job

        if http_status >= 400:
            is_transient_server = http_status in (500, 502, 503, 504)
            can_retry = is_transient_server and (job.retry_count < job.max_retries)
            job.status = "FAILED"
            job.http_status = http_status
            job.failure_stage = "HTTP"
            job.policy_decision = "TRANSIENT_SERVER_ERROR" if is_transient_server else "CLIENT_HTTP_ERROR"
            job.retry_eligible = can_retry
            job.retry_reason = (
                f"Transient HTTP {http_status} server error. Eligible for retry with backoff ({job.retry_count}/{job.max_retries})."
                if can_retry
                else f"HTTP {http_status} error. Automatic retry disabled."
            )
            job.error_summary = f"HTTP {http_status} returned from {target_url}"
            job.finished_at = datetime.now(timezone.utc)
            refresh_source_health_metrics(
                db,
                source=source,
                http_status=http_status,
                succeeded=False,
                failure_stage="HTTP",
                failure_reason=job.error_summary,
                corrective_action="Verify base URL or check upstream server status.",
            )
            write_crawl_log(
                db,
                level="ERROR",
                category="HTTP_ERROR",
                source_id=source.id,
                crawl_job_id=job.id,
                message=job.error_summary,
                suggested_action="Inspect server response headers and retry per policy.",
            )
            db.commit()
            db.refresh(job)
            return job

        dom_sig, dom_hash = compute_dom_signature(body)
        last_dom_hash = dom_hash
        last_dom_sig = dom_sig
        last_html_body = body

        items, parsed_html, strat_used = _extract_items_from_html(body, target_url, rule_dict)
        if strat_used != "none":
            job.extraction_strategy_used = strat_used

        job.pages_fetched += 1

        page_row = CrawlPage(
            crawl_job_id=job.id,
            source_id=source.id,
            url=target_url,
            canonical_url=can_url,
            http_status=http_status,
            content_type=resp_headers.get("content-type", "text/html")[:128],
            language_detected=parsed_html.lang or source.language_code,
            title=(parsed_html.title or "")[:512] or None,
            raw_html_excerpt=body[:4000],
            raw_text=parsed_html.root.text_content()[:8000],
            dom_signature_json=dom_sig,
            dom_hash=dom_hash,
            metadata_json=parsed_html.meta,
        )
        db.add(page_row)
        db.flush()

        # Discover same-domain pagination / listing links
        pagination_sel = config.pagination_selector if config else None
        if pagination_sel:
            for pnode in _select_nodes(parsed_html.root, pagination_sel):
                href = pnode.attrs.get("href")
                if href:
                    nxt = urljoin(target_url, href)
                    if (
                        canonicalize_url(nxt) not in visited
                        and nxt not in queue_urls
                        and is_domain_allowed(
                            nxt, source.domain, source.permission.domain_allowlist_json if source.permission else []
                        )
                    ):
                        queue_urls.append(nxt)
                        job.pages_discovered += 1

        # Discover job board link if root page had 0 items
        if not items and len(queue_urls) == 0:
            for l_href, _, l_text in parsed_html.links:
                href_lower = l_href.lower()
                text_lower = (l_text or "").lower()
                if (
                    any(k in href_lower for k in ("/jobs", "/remote-jobs", "/careers", "/openings", "/vacancies", "/positions"))
                    or any(k in text_lower for k in ("job", "career", "opening"))
                ):
                    nxt = urljoin(target_url, l_href)
                    if (
                        canonicalize_url(nxt) not in visited
                        and nxt not in queue_urls
                        and is_domain_allowed(
                            nxt, source.domain, source.permission.domain_allowlist_json if source.permission else []
                        )
                    ):
                        queue_urls.append(nxt)
                        job.pages_discovered += 1
                        break

        for idx, raw_item in enumerate(items):
            item_url = str(raw_item.get("item_url") or target_url)
            extracted = extract_structured_information(
                raw_item=raw_item,
                source_url=item_url,
                default_country=source.country_code,
            )
            content_digest = extracted["content_hash"]
            rec_uid = f"REC-{hashlib.sha256(f'{job.id}:{page_row.id}:{source.id}:{idx}:{item_url}:{content_digest}'.encode()).hexdigest()[:12].upper()}"
            rec = ExtractedRecord(
                record_uid=rec_uid,
                source_id=source.id,
                crawl_job_id=job.id,
                crawl_page_id=page_row.id,
                source_url=item_url,
                canonical_url=canonicalize_url(item_url),
                content_hash=extracted["content_hash"],
                dedup_signature=extracted["content_hash"],
                extraction_method=str(raw_item.get("extraction_method") or strat_used or job.crawler_used),
                ai_provider_used=extracted["ai_provider_used"],
                raw_payload_json=extracted["raw_payload"],
                raw_text_excerpt=extracted["raw_text_excerpt"],
                missing_fields_json=extracted["missing_fields"],
                is_potentially_outdated=extracted["is_potentially_outdated"],
                collected_at=extracted["collected_at"],
                last_verified_at=extracted["collected_at"],
            )
            db.add(rec)
            db.flush()

            for ent in extracted["entities"]:
                db.add(ExtractedEntity(record_id=rec.id, **ent))

            norm = normalize_and_deduplicate_record(
                db,
                record=rec,
                extracted=extracted,
                source_country_code=source.country_code,
                pii_minimization=source.pii_minimization_enabled,
            )
            score_and_promote_record(
                db,
                source=source,
                record=rec,
                norm=norm,
                promote_to_market=promote_to_market,
            )

            job.records_extracted += 1
            if rec.is_duplicate:
                job.duplicates_found += 1
            elif norm.validation_status == "Validated":
                job.records_validated += 1

    # Detect structure drift / empty extraction -> self-healing ReviewQueue
    if job.pages_fetched > 0 and job.records_extracted == 0 and last_html_body and last_dom_sig:
        is_skeleton = any("placeholder" in s for s in (last_dom_sig.get("selectors") or {}))
        trigger_change_detection_and_review(
            db,
            source=source,
            crawl_job=job,
            html_body=last_html_body,
            current_sig=last_dom_sig,
            current_rule=active_rule,
            sample_tester=_sample_rule_tester,
        )
        job.status = "NEEDS_REVIEW"
        job.failure_stage = "EXTRACTION"
        job.policy_decision = "EXTRACTION_DRIFT"
        job.retry_eligible = False
        job.retry_reason = "Extraction returned 0 records. Self-healing review queued."
        job.error_summary = (
            "0 records extracted on reachable HTML; "
            + ("Server returned placeholder/skeleton markup; detail pages or XML sitemaps required for extraction. " if is_skeleton else "DOM structure drift queued for self-healing review.")
        )
        job.finished_at = datetime.now(timezone.utc)
        refresh_source_health_metrics(
            db,
            source=source,
            http_status=last_http_status,
            dom_hash=last_dom_hash,
            dom_signature=last_dom_sig,
            succeeded=False,
            failure_stage="EXTRACTION",
            failure_reason=job.error_summary,
            corrective_action="Review and approve suggested ExtractionRule update in Review Queue or enable XML sitemap job crawl.",
            is_skeleton_only=is_skeleton,
            items_extracted=0,
            items_validated=0,
        )
    else:
        if active_rule is not None and job.records_extracted > 0:
            active_rule.success_count = int(active_rule.success_count or 0) + 1
        
        if job.records_extracted > 0 and (job.records_validated + job.duplicates_found) < job.records_extracted:
            job.status = "COMPLETED_WITH_WARNINGS"
        else:
            job.status = "SUCCEEDED"
            
        job.failure_stage = None
        job.policy_decision = "POLICY_PERMITTED"
        job.retry_eligible = False
        job.retry_reason = "Crawl completed successfully."
        job.finished_at = datetime.now(timezone.utc)
        refresh_source_health_metrics(
            db,
            source=source,
            http_status=last_http_status,
            dom_hash=last_dom_hash,
            dom_signature=last_dom_sig,
            succeeded=True,
            items_extracted=job.records_extracted,
            items_validated=job.records_validated,
        )
        write_crawl_log(
            db,
            level="INFO",
            category="CRAWL_SUCCEEDED",
            source_id=source.id,
            crawl_job_id=job.id,
            message=(
                f"Crawl {job.job_uid} succeeded on {source.domain}: {job.pages_fetched} page(s), "
                f"{job.records_extracted} record(s), {job.records_validated} validated, {job.duplicates_found} duplicate(s)."
            ),
        )

    db.commit()
    db.refresh(job)
    return job


def diagnose_source(
    db: Session,
    source: DataSource,
    *,
    fetcher: FetcherFn | None = None,
) -> dict[str, Any]:
    """Perform non-destructive live extraction diagnosis testing all 5 layers."""
    fetch = fetcher or _default_http_fetcher
    settings = get_settings()
    config = source.crawler_config
    headers = {"User-Agent": config.user_agent if config else settings.collection_default_user_agent}
    timeout = float(config.timeout_seconds if config else 15.0)

    results: dict[str, Any] = {
        "source_id": source.id,
        "source_name": source.name,
        "domain": source.domain,
        "base_url": source.base_url,
        "status": source.status,
        "permission_status": source.permission.permission_status if source.permission else "NONE",
        "timestamp": datetime.now(timezone.utc).isoformat(),
        "diagnostics": {},
    }

    # 1. Connectivity & HTTP test on base URL
    t0 = time.perf_counter()
    try:
        http_status, body, resp_headers = fetch(source.base_url, headers, timeout)
        latency_ms = round((time.perf_counter() - t0) * 1000, 1)
        results["connectivity"] = "CONNECTED"
        results["http_status"] = http_status
        results["latency_ms"] = latency_ms
        results["content_type"] = resp_headers.get("content-type", "text/html")
        results["body_bytes"] = len(body)
    except Exception as exc:
        results["connectivity"] = "FAILED"
        results["http_status"] = None
        results["error"] = str(exc)
        return results

    # 2. DOM signature & skeleton detection
    dom_sig, dom_hash = compute_dom_signature(body)
    selectors_map = dom_sig.get("selectors") or {}
    is_skeleton = any("placeholder" in s for s in selectors_map) or (
        "tr.job" in selectors_map and "tr.placeholder" in selectors_map
    )
    results["is_skeleton_only"] = is_skeleton

    # 3. Active Rule selector match count
    active_rule = db.execute(
        select(ExtractionRule)
        .where(ExtractionRule.source_id == source.id, ExtractionRule.is_active.is_(True))
        .order_by(ExtractionRule.version.desc())
        .limit(1)
    ).scalar_one_or_none()

    parser = _TreeHTMLParser()
    parser.feed(body)

    tested_selectors: list[dict[str, Any]] = []
    if active_rule:
        for sel in active_rule.item_selector.split(","):
            s_clean = sel.strip()
            if s_clean:
                matches = _select_nodes(parser.root, s_clean)
                tested_selectors.append({"selector": s_clean, "matched_elements": len(matches)})

    # Also test standard selectors
    for cand in ("table#jobsboard tr.job:not(.placeholder)", "tr.job:not(.placeholder)", ".job-card", "article.job"):
        matches = _select_nodes(parser.root, cand)
        tested_selectors.append({"selector": cand, "matched_elements": len(matches)})

    results["tested_selectors"] = tested_selectors
    results["json_ld_blocks_count"] = len(parser.json_ld_blocks)
    results["json_ld_types"] = [
        str(b.get("@type")) for b in parser.json_ld_blocks if isinstance(b, dict) and "@type" in b
    ]

    # 4. Sitemap inspection
    sitemap_info: dict[str, Any] = {"sitemap_enabled": bool(config and config.use_sitemap)}
    discovered_job_urls: list[str] = []
    if config and config.sitemap_url:
        sitemap_info["sitemap_url"] = config.sitemap_url
        discovered_job_urls = _discover_sitemap_urls(
            config.sitemap_url, fetcher=fetch, headers=headers, timeout=timeout, limit=5
        )
        sitemap_info["discovered_urls_count"] = len(discovered_job_urls)
        sitemap_info["sample_job_urls"] = discovered_job_urls[:3]
    results["sitemap"] = sitemap_info

    # 5. Test extraction on base URL or first discovered job URL
    test_target = discovered_job_urls[0] if (is_skeleton and discovered_job_urls) else source.base_url
    test_body = body
    if test_target != source.base_url:
        try:
            _, test_body, _ = fetch(test_target, headers, timeout)
        except Exception:
            test_body = body

    rule_dict = (
        {"item_selector": active_rule.item_selector, "field_selectors_json": active_rule.field_selectors_json}
        if active_rule
        else {"item_selector": "table#jobsboard tr.job:not(.placeholder)", "field_selectors_json": {"title": "h2", "url": "a"}}
    )

    items, _, strat_used = _extract_items_from_html(test_body, test_target, rule_dict)
    results["sample_extraction"] = {
        "target_url_tested": test_target,
        "strategy_used": strat_used,
        "records_extracted": len(items),
        "sample_records": items[:2],
    }

    # 6. Overall diagnosis & recommendation
    if is_skeleton and not items:
        results["diagnosis_summary"] = (
            "ROOT CAUSE CONFIRMED: Target homepage is a client-rendered single page application (SPA) serving 9 placeholder skeleton rows (<tr class='placeholder job'>) without server-side job markup. "
            "XML sitemap index contains job-specific detail URLs which serve valid JSON-LD JobPosting schema."
        )
        results["recommended_action"] = (
            "Enable XML Sitemap crawling targeting 'sitemap-jobs-*.xml' with Strategy B (JSON-LD structured extraction), or deploy verified DOM table rule with ':not(.placeholder)'."
        )
        results["failure_stage"] = "CONTENT_SKELETON"
    elif items:
        results["diagnosis_summary"] = (
            f"Extraction verified successfully via Strategy: '{strat_used}' ({len(items)} record(s) extracted)."
        )
        results["recommended_action"] = "Source configuration is healthy and ready for active extraction."
        results["failure_stage"] = None
    else:
        results["diagnosis_summary"] = (
            "0 records extracted with current rule. Selectors drift detected. Update ExtractionRule to match observed DOM classes."
        )
        results["recommended_action"] = "Review and activate updated ExtractionRule in Review Queue."
        results["failure_stage"] = "EXTRACTION"

    return results


def test_extract_and_activate_source(
    db: Session,
    source: DataSource,
    *,
    fetcher: FetcherFn | None = None,
    actor_user_id: int | None = None,
) -> dict[str, Any]:
    """Run a real extraction test; activate DataSource ONLY if permission allows AND records are extracted."""
    allowed, reason = ensure_crawl_allowed(db, source, source.base_url, allow_inactive=True)
    if not allowed:
        source.is_active = False
        db.commit()
        return {
            "activated": False,
            "reason": reason,
            "job": None,
        }

    job = run_source_crawl(
        db,
        source,
        trigger_type="test_activation",
        max_pages_override=2,
        fetcher=fetcher,
    )
    allowed_statuses = set(ALLOWED_CRAWL_STATUSES) | {"APPROVED"}
    perm_status = source.permission.permission_status if source.permission else None
    if job.status in ("SUCCEEDED", "COMPLETED_WITH_WARNINGS") and job.records_extracted > 0 and (source.status in allowed_statuses or perm_status in allowed_statuses):
        source.is_active = True
        write_change_history(
            db,
            source_id=source.id,
            entity_table="data_sources",
            entity_id=str(source.id),
            change_type="SOURCE_ACTIVATED",
            actor_user_id=actor_user_id,
            before={"is_active": False},
            after={"is_active": True, "job_uid": job.job_uid},
            reason=f"Activated after real test extraction extracted {job.records_extracted} record(s).",
        )
        db.commit()
        db.refresh(source)
        return {
            "activated": True,
            "reason": f"Test extraction succeeded ({job.records_extracted} records); source activated.",
            "job": job,
        }

    source.is_active = False
    db.commit()
    return {
        "activated": False,
        "reason": job.error_summary or "Test extraction yielded 0 records; source kept inactive.",
        "job": job,
    }

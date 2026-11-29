"""Fixed public source adapters. Only reviewed search terms leave the service."""

import json
import re
from collections import deque
from threading import Lock
from time import monotonic
from datetime import UTC, datetime
from urllib.error import HTTPError, URLError
from urllib.parse import urlencode, urlsplit
from urllib.request import Request, build_opener

from services.product_intelligence.schemas import (
    Candidate,
    Evidence,
    IssueCheck,
    PublicQuery,
    Source,
    SourceCheck,
)
from services.retrieval.ollama import NoRedirect

GITHUB = "https://api.github.com"
APPLE = "https://itunes.apple.com"
MAX_BYTES = 1_048_576
REPOSITORY = re.compile(r"[A-Za-z0-9][A-Za-z0-9-]{0,38}/[A-Za-z0-9_.-]{1,100}")


class SourceUnavailable(RuntimeError):
    def __init__(self, rate_limited=False):
        self.rate_limited = rate_limited


# Bound this application's share of upstream anonymous quotas.
_request_lock = Lock()
_windows = {
    (GITHUB, "all"): deque(),
    (GITHUB, "search"): deque(),
    (APPLE, "all"): deque(),
}


def reserve(origin, path):
    limits = (
        [("all", 3600, 50), ("search", 60, 8)]
        if origin == GITHUB and path == "/search/repositories"
        else [("all", 3600, 50)]
        if origin == GITHUB
        else [("all", 60, 16)]
    )
    now = monotonic()
    with _request_lock:
        for key, seconds, cap in limits:
            window = _windows[origin, key]
            while window and now - window[0] >= seconds:
                window.popleft()
            if len(window) >= cap:
                raise SourceUnavailable(rate_limited=True)
        for key, _, _ in limits:
            _windows[origin, key].append(now)


def fetch_json(origin, path, parameters):
    reserve(origin, path)
    headers = {"User-Agent": "PatentScope-Product-Research/1"}
    if origin == GITHUB:
        headers["Accept"] = "application/vnd.github+json"
        headers["X-GitHub-Api-Version"] = "2022-11-28"
    request = Request(f"{origin}{path}?{urlencode(parameters)}", headers=headers)
    try:
        with build_opener(NoRedirect()).open(request, timeout=6) as response:
            data = response.read(MAX_BYTES + 1)
        if len(data) > MAX_BYTES:
            raise SourceUnavailable()
        return json.loads(data)
    except HTTPError as exc:
        raise SourceUnavailable(
            exc.code == 429
            or (
                exc.code == 403
                and (
                    exc.headers.get("X-RateLimit-Remaining") == "0"
                    or bool(exc.headers.get("Retry-After"))
                )
            )
        ) from exc
    except (URLError, OSError, ValueError, RecursionError) as exc:
        raise SourceUnavailable() from exc


def clean_text(value, limit):
    return " ".join(value.split())[:limit] if isinstance(value, str) else ""


def safe_link(value, host=None):
    if (
        not isinstance(value, str)
        or len(value) > 1024
        or any(char.isspace() or char in "<>\\" or ord(char) < 32 for char in value)
    ):
        return None
    try:
        parsed = urlsplit(value)
        if (
            parsed.scheme == "https"
            and parsed.hostname
            and (host is None or parsed.hostname == host)
            and parsed.username is None
            and parsed.password is None
            and parsed.port in (None, 443)
        ):
            return value
    except ValueError:
        pass
    return None


def timestamp(value):
    try:
        result = datetime.fromisoformat(value)
        return result if result.tzinfo else None
    except (ValueError, TypeError):
        return None


def github_candidate(row, query, now):
    key = clean_text(row.get("full_name"), 141)
    if not REPOSITORY.fullmatch(key) or row.get("private") is not False:
        return None
    license_info = row.get("license")
    license_id = (
        clean_text(license_info.get("spdx_id"), 60)
        if isinstance(license_info, dict)
        else ""
    )
    return Candidate(
        id=f"github:{key.lower()}",
        name=key,
        source="github",
        lanes=[query.lane],
        listing=Evidence(
            url=f"https://github.com/{key}",
            quote=clean_text(row.get("description"), 1600),
            retrieved_at=now,
            kind="listing",
        ),
        official_site=safe_link(row.get("homepage")),
        license=license_id if license_id not in {"", "NOASSERTION", "NONE"} else None,
        pushed_at=timestamp(row.get("pushed_at")),
        archived=row.get("archived") if isinstance(row.get("archived"), bool) else None,
        has_issues=row.get("has_issues") is True,
    )


def apple_candidate(row, query, now):
    track = row.get("trackId")
    link = safe_link(row.get("trackViewUrl"), "apps.apple.com")
    name = clean_text(row.get("trackName"), 150)
    if type(track) is not int or track <= 0 or not link or not name:
        return None
    return Candidate(
        id=f"app_store:{track}",
        name=name,
        source="app_store",
        lanes=[query.lane],
        listing=Evidence(
            url=link,
            quote=clean_text(row.get("description"), 1600),
            retrieved_at=now,
            kind="listing",
        ),
        official_site=safe_link(row.get("sellerUrl")),
        listed_price=clean_text(row.get("formattedPrice"), 40) or None,
    )


def discover(source: Source, query: PublicQuery):
    now = datetime.now(UTC)
    try:
        if source == "github":
            body = fetch_json(
                GITHUB,
                "/search/repositories",
                {
                    "q": f"{query.term} in:name,description,topics fork:false",
                    "per_page": 4,
                },
            )
            key, parse = "items", github_candidate
        else:
            body = fetch_json(
                APPLE,
                "/search",
                {"term": query.term, "country": "tw", "entity": "software", "limit": 4},
            )
            key, parse = "results", apple_candidate
        if not isinstance(body, dict) or not isinstance(body.get(key), list):
            raise SourceUnavailable()
        rows = body[key][:4]
        found = [
            item
            for row in rows
            if isinstance(row, dict)
            if (item := parse(row, query, now)) is not None
        ]
        partial = len(found) != len(rows) or body.get("incomplete_results") is True
        status = "partial" if partial else "ok" if found else "empty"
    except SourceUnavailable as exc:
        found = []
        status = "rate_limited" if exc.rate_limited else "unavailable"
    return SourceCheck(
        source=source, term=query.term, status=status, checked_at=now, count=len(found)
    ), found


def issue_signals(candidate):
    now = datetime.now(UTC)
    try:
        if candidate.source != "github" or not REPOSITORY.fullmatch(candidate.name):
            raise SourceUnavailable()
        body = fetch_json(
            GITHUB,
            f"/repos/{candidate.name}/issues",
            {"state": "open", "sort": "updated", "per_page": 6},
        )
        if not isinstance(body, list):
            raise SourceUnavailable()
        items = []
        for row in body[:6]:
            if not isinstance(row, dict) or "pull_request" in row:
                continue
            number = row.get("number")
            title = clean_text(row.get("title"), 180)
            if type(number) is int and number > 0 and title:
                items.append(
                    Evidence(
                        url=f"{candidate.listing.url}/issues/{number}",
                        quote=title,
                        retrieved_at=now,
                        kind="issue",
                    )
                )
        status = "ok" if items else "empty"
    except SourceUnavailable as exc:
        items = []
        status = "rate_limited" if exc.rate_limited else "unavailable"
    return IssueCheck(
        candidate_id=candidate.id, status=status, items=items, checked_at=now
    )

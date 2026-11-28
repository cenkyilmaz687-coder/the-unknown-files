
"""Find independent source candidates for discovered topics.

Input : data/discovered_topics.json
Output: data/verified_topics.json
Cache : data/source_search_cache.json

GDELT and Bing are searched for every topic.
Results are deduplicated by publisher domain.
Up to 12 candidates per topic are checked for link accessibility.

IMPORTANT:
- Search results are candidates, not verified evidence.
- Link accessibility does not establish reliability.
- Publisher-domain difference does not prove editorial independence.
- No candidate is automatically marked fact-verified.
"""

from __future__ import annotations

import base64
import hashlib
import json
import re
import sys
import time
import xml.etree.ElementTree as ET

from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timezone
from pathlib import Path
from urllib.error import HTTPError, URLError
from urllib.parse import (
    parse_qs,
    urlencode,
    urlparse,
    urlunparse,
    unquote,
)
from urllib.request import Request, urlopen


HERE = Path(__file__).resolve().parent
DATA = HERE / "data"

INPUT = DATA / "discovered_topics.json"
OUTPUT = DATA / "verified_topics.json"
CACHE_FILE = DATA / "source_search_cache.json"

USER_AGENT = "THE-UNKNOWN-FILES-research-bot/4.0"

TIMEOUT = 8

MAX_CANDIDATES_PER_TOPIC = 12
MAX_LINK_CHECKS_PER_TOPIC = 12
MAX_WORKERS = 8

MIN_MATCH_SCORE = 2
CACHE_TTL_SECONDS = 24 * 60 * 60

GDELT_MIN_INTERVAL = 5.2
_LAST_GDELT_CALL = 0.0

NON_PUBLISHER_DOMAINS = {
    "bing.com",
    "microsoft.com",
    "google.com",
    "google.co.uk",
    "gdeltproject.org",
    "yahoo.com",
    "msn.com",
    "duckduckgo.com",
    "search.brave.com",
    "feedly.com",
    "flipboard.com",
    "smartnews.com",
    "newsbreak.com",
    "ground.news",
}

TRACKING_PARAMS = {
    "utm_source",
    "utm_medium",
    "utm_campaign",
    "utm_term",
    "utm_content",
    "utm_name",
    "gclid",
    "fbclid",
    "mc_cid",
    "mc_eid",
    "ocid",
    "cvid",
}

STOP = set("""
the a an and or of in on for to from with by as at is are was were
be been this that new how why what who when where into over after
before about latest says say could may might their its his her they
them we you it has have had did does do not no mystery mysterious
strange unexplained unknown discovery discovers discovered scientists
scientist study research researchers says said reveals revealed found
finds ancient first second third space earth world reaches reach
reached reaching one two update updates breakthrough milestone report
reports now
""".split())


def now_iso() -> str:
    return (
        datetime.now(timezone.utc)
        .replace(microsecond=0)
        .isoformat()
        .replace("+00:00", "Z")
    )


def load_json(path: Path, default):
    """Read optional files without hiding malformed JSON."""
    if not path.exists():
        return default

    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except (json.JSONDecodeError, OSError) as exc:
        raise RuntimeError(
            f"JSON dosyası okunamadı: {path} - {exc}"
        ) from exc


def save_json(path: Path, value) -> None:
    """Write JSON atomically."""
    path.parent.mkdir(parents=True, exist_ok=True)

    temp = path.with_suffix(path.suffix + ".tmp")

    try:
        temp.write_text(
            json.dumps(
                value,
                ensure_ascii=False,
                indent=2,
            ) + "\n",
            encoding="utf-8",
        )

        temp.replace(path)

    except OSError:
        if temp.exists():
            temp.unlink()
        raise


def get_url(
    url: str,
    accept: str = (
        "application/json, application/rss+xml, "
        "application/xml, text/xml, */*"
    ),
    timeout: int = TIMEOUT,
):
    request = Request(
        url,
        headers={
            "User-Agent": USER_AGENT,
            "Accept": accept,
        },
    )

    with urlopen(request, timeout=timeout) as response:
        return (
            response.status,
            response.read(2_500_000).decode(
                "utf-8",
                "replace",
            ),
        )


def cache_read(cache: dict, key: str) -> list[dict] | None:
    record = cache.get(key)

    if (
        not isinstance(record, dict)
        or not isinstance(record.get("items"), list)
    ):
        return None

    try:
        saved = datetime.fromisoformat(
            record["saved_at"].replace("Z", "+00:00")
        )

        age = (
            datetime.now(timezone.utc) - saved
        ).total_seconds()

    except (KeyError, ValueError, TypeError):
        return None

    if 0 <= age < CACHE_TTL_SECONDS:
        return record["items"]

    return None


def cache_write(
    cache: dict,
    key: str,
    items: list[dict],
) -> None:
    cache[key] = {
        "saved_at": now_iso(),
        "items": items,
    }


def norm_words(text: str) -> list[str]:
    text = (
        (text or "")
        .casefold()
        .replace("ı", "i")
        .replace("İ", "i")
    )

    return [
        word
        for word in re.findall(r"[a-z0-9]{3,}", text)
        if word not in STOP and not word.isdigit()
    ]


def terms_for(title: str, summary: str) -> list[str]:
    result = []

    for word in norm_words(title) + norm_words(summary):
        if word not in result:
            result.append(word)

        if len(result) == 10:
            break

    return result


def match_score(topic_text: str, candidate_title: str) -> int:
    topic_words = set(norm_words(topic_text))
    candidate_words = set(norm_words(candidate_title))

    if not topic_words or not candidate_words:
        return 0

    return len(topic_words & candidate_words)


def host_of(url: str) -> str:
    try:
        host = (
            urlparse(url).hostname or ""
        ).lower().rstrip(".")

    except ValueError:
        return ""

    return host[4:] if host.startswith("www.") else host


def is_non_publisher_host(host: str) -> bool:
    host = (host or "").lower().rstrip(".")

    if not host:
        return True

    return any(
        host == domain or host.endswith("." + domain)
        for domain in NON_PUBLISHER_DOMAINS
    )


def publisher_key(url: str, publisher: str = "") -> str:
    """
    Group domains for candidate deduplication.

    This is a domain-level grouping only.
    It does NOT identify parent companies or ownership.
    """
    host = host_of(url)

    if not host or is_non_publisher_host(host):
        return ""

    parts = host.split(".")

    if (
        len(parts) >= 3
        and parts[-2] in {
            "co",
            "com",
            "org",
            "gov",
            "ac",
            "edu",
            "net",
        }
    ):
        return ".".join(parts[-3:])

    return ".".join(parts[-2:]) if len(parts) >= 2 else host


def canonical_url(url: str) -> str:
    try:
        parsed = urlparse((url or "").strip())

    except ValueError:
        return ""

    if (
        parsed.scheme.lower() not in {"http", "https"}
        or not parsed.hostname
    ):
        return ""

    host = parsed.hostname.lower().rstrip(".")

    if host.startswith("www."):
        host = host[4:]

    try:
        port = parsed.port

    except ValueError:
        return ""

    netloc = host

    if port and not (
        parsed.scheme.lower() == "https" and port == 443
    ) and not (
        parsed.scheme.lower() == "http" and port == 80
    ):
        netloc = f"{host}:{port}"

    query_parts = []

    for part in parsed.query.split("&") if parsed.query else []:
        key = part.split("=", 1)[0].lower()

        if key not in TRACKING_PARAMS:
            query_parts.append(part)

    return urlunparse((
        parsed.scheme.lower(),
        netloc,
        parsed.path or "/",
        "",
        "&".join(query_parts),
        "",
    ))


def _decode_bing_destination(value: str) -> str:
    if not value:
        return ""

    value = unquote(value.strip())

    if value.startswith("a1"):
        encoded = value[2:]

        try:
            encoded += "=" * (-len(encoded) % 4)

            decoded = base64.urlsafe_b64decode(
                encoded
            ).decode("utf-8", "replace")

            decoded = unquote(decoded)

            if decoded.startswith(("http://", "https://")):
                return decoded

        except (ValueError, UnicodeDecodeError):
            pass

    return (
        value
        if value.startswith(("http://", "https://"))
        else ""
    )


def extract_bing_destination(url: str) -> str:
    try:
        params = parse_qs(urlparse(url).query)

    except ValueError:
        return ""

    if host_of(url) != "bing.com":
        return ""

    for key in ("url", "u", "target", "destination"):
        for value in params.get(key, []):
            destination = _decode_bing_destination(value)

            if (
                destination
                and not is_non_publisher_host(
                    host_of(destination)
                )
            ):
                return canonical_url(destination)

    return ""


def resolve_bing_url(url: str) -> tuple[str, str]:
    if not url:
        return "", "invalid_url"

    if not is_non_publisher_host(host_of(url)):
        normalized = canonical_url(url)

        return (
            (normalized, "direct")
            if normalized
            else ("", "invalid_url")
        )

    extracted = extract_bing_destination(url)

    if extracted:
        return extracted, "destination_parameter"

    try:
        request = Request(
            url,
            headers={
                "User-Agent": USER_AGENT,
                "Accept": "text/html,application/xhtml+xml,*/*",
                "Range": "bytes=0-2047",
            },
        )

        with urlopen(request, timeout=TIMEOUT) as response:
            final_url = canonical_url(response.geturl())

        if (
            final_url
            and not is_non_publisher_host(host_of(final_url))
        ):
            return final_url, "http_redirect"

    except HTTPError as exc:
        final_url = canonical_url(exc.geturl() or "")

        if (
            final_url
            and not is_non_publisher_host(host_of(final_url))
        ):
            return final_url, "http_redirect"

    except (URLError, TimeoutError, OSError, ValueError):
        pass

    return "", "unresolved_redirect"


def candidate(
    url: str,
    title: str,
    publisher: str,
    provider: str,
    topic_text: str,
) -> dict | None:
    normalized_url = canonical_url(url)

    if not normalized_url or not title:
        return None

    host = host_of(normalized_url)

    if is_non_publisher_host(host):
        return None

    key = publisher_key(normalized_url)

    if not key:
        return None

    score = match_score(topic_text, title)

    if score < MIN_MATCH_SCORE:
        return None

    return {
        "url": normalized_url,
        "title": title.strip(),
        "publisher": host,
        "domain": host,
        "provider": provider,
        "relevance_score": score,

        # Bu kayıt yalnızca kaynak adayıdır.
        "source_type": "independent_candidate",
        "claim_supported": "",
        "source_status": "unverified",
        "link_status": "not_checked",
        "link_check": "unchecked",
        "redirect_status": "direct",
        "independence_status": (
            "not_confirmed_manual_editorial_review_required"
        ),
    }


def search_gdelt(
    title: str,
    summary: str,
    cache: dict,
) -> list[dict]:
    key = "v4:gdelt:" + hashlib.sha1(
        (title + "|" + summary).encode()
    ).hexdigest()

    cached = cache_read(cache, key)

    if cached is not None:
        return cached

    terms = terms_for(title, summary)

    if len(terms) < 2:
        return []

    queries = [
        '"' + " ".join(terms[:3]) + '"',
        " ".join(terms[:5]),
    ]

    if len(terms) >= 6:
        queries.append(" ".join(terms[2:8]))

    found = []
    seen_urls = set()

    global _LAST_GDELT_CALL

    for query in queries:
        wait = GDELT_MIN_INTERVAL - (
            time.monotonic() - _LAST_GDELT_CALL
        )

        if wait > 0:
            time.sleep(wait)

        _LAST_GDELT_CALL = time.monotonic()

        params = urlencode({
            "query": query,
            "mode": "ArtList",
            "format": "json",
            "maxrecords": "50",
            "sort": "HybridRel",
        })

        try:
            _, body = get_url(
                "https://api.gdeltproject.org/api/v2/doc/doc?"
                + params
            )

            payload = json.loads(body)

            for row in payload.get("articles", []):
                item = candidate(
                    row.get("url", ""),
                    row.get("title", ""),
                    row.get("domain", ""),
                    "GDELT",
                    title + " " + summary,
                )

                if item and item["url"] not in seen_urls:
                    seen_urls.add(item["url"])
                    found.append(item)

        except (
            HTTPError,
            URLError,
            TimeoutError,
            OSError,
            ValueError,
            json.JSONDecodeError,
        ):
            continue

    cache_write(cache, key, found)

    return found


def search_bing(
    title: str,
    summary: str,
    cache: dict,
) -> list[dict]:
    key = "v4:bing:" + hashlib.sha1(
        (title + "|" + summary).encode()
    ).hexdigest()

    cached = cache_read(cache, key)

    if cached is not None:
        return cached

    terms = terms_for(title, summary)

    if len(terms) < 2:
        return []

    queries = [
        " ".join(terms[:6]),
        (
            " ".join(terms[2:8])
            if len(terms) >= 6
            else " ".join(terms)
        ),
    ]

    raw_rows = []

    for query in queries:
        params = urlencode({
            "q": query,
            "format": "rss",
            "setlang": "en-US",
            "cc": "US",
        })

        try:
            _, body = get_url(
                "https://www.bing.com/news/search?" + params,
                (
                    "application/rss+xml, application/xml, "
                    "text/xml, */*"
                ),
            )

            root = ET.fromstring(body)

            namespaces = {
                "news": (
                    "http://schemas.microsoft.com/"
                    "News/2007/10/News"
                )
            }

            for row in root.findall(".//item"):
                raw_link = (
                    row.findtext("link") or ""
                ).strip()

                heading = (
                    row.findtext("title") or ""
                ).strip()

                source_label = row.findtext(
                    "news:Source",
                    default="",
                    namespaces=namespaces,
                ).strip()

                if raw_link and heading:
                    raw_rows.append((
                        raw_link,
                        heading,
                        source_label,
                    ))

        except (
            HTTPError,
            URLError,
            TimeoutError,
            OSError,
            ET.ParseError,
            ValueError,
        ):
            continue

    def resolve_row(row):
        raw_link, heading, source_label = row

        resolved_url, resolution_status = (
            resolve_bing_url(raw_link)
        )

        return (
            resolved_url,
            resolution_status,
            heading,
            source_label,
        )

    found = []
    seen_urls = set()
    unresolved = 0

    with ThreadPoolExecutor(
        max_workers=MAX_WORKERS
    ) as executor:
        resolved_rows = list(
            executor.map(resolve_row, raw_rows)
        )

    for (
        resolved_url,
        resolution_status,
        heading,
        source_label,
    ) in resolved_rows:

        if not resolved_url:
            unresolved += 1
            continue

        item = candidate(
            resolved_url,
            heading,
            source_label,
            "Bing News",
            title + " " + summary,
        )

        if item and item["url"] not in seen_urls:
            item["redirect_status"] = resolution_status

            seen_urls.add(item["url"])
            found.append(item)

    for item in found:
        item["unresolved_bing_redirects_in_search"] = unresolved

    cache_write(cache, key, found)

    return found


def check_link_details(
    url: str,
) -> tuple[str, int | None, str]:
    """Return link status, HTTP code and final URL."""

    for method in ("HEAD", "GET"):
        try:
            headers = {
                "User-Agent": USER_AGENT,
                "Accept": (
                    "text/html,application/xhtml+xml,*/*"
                ),
            }

            if method == "GET":
                headers["Range"] = "bytes=0-2047"

            request = Request(
                url,
                headers=headers,
                method=method,
            )

            with urlopen(request, timeout=TIMEOUT) as response:
                code = response.status
                final_url = canonical_url(response.geturl())

                if 200 <= code < 400:
                    return "accessible", code, final_url

                return "unavailable", code, final_url

        except HTTPError as exc:
            final_url = canonical_url(
                exc.geturl() or url
            )

            if exc.code == 403 and method == "HEAD":
                continue

            if exc.code in (403, 429):
                return "blocked", exc.code, final_url

            if (
                method == "HEAD"
                and exc.code in (400, 405, 501)
            ):
                continue

            if 500 <= exc.code <= 599:
                return "unknown", exc.code, final_url

            return "unavailable", exc.code, final_url

        except (
            URLError,
            TimeoutError,
            OSError,
            ValueError,
        ):
            if method == "HEAD":
                continue

            return "unknown", None, url

    return "unknown", None, url


def check_link(url: str) -> tuple[str, int | None]:
    status, http_status, _ = check_link_details(url)

    return status, http_status


def _headline_overlap(a: str, b: str) -> float:
    words_a = set(norm_words(a))
    words_b = set(norm_words(b))

    if not words_a or not words_b:
        return 0.0

    return (
        len(words_a & words_b)
        / len(words_a | words_b)
    )


def process_topic(topic: dict, cache: dict) -> dict:
    title = str(topic.get("title", "")).strip()

    summary = str(
        topic.get("summary", topic.get("description", ""))
    ).strip()

    original_url = str(
        topic.get("link", "")
    ).strip()

    original_host = publisher_key(original_url)

    print("    GDELT aranıyor...", flush=True)

    gdelt_candidates = search_gdelt(
        title,
        summary,
        cache,
    )

    print("    Bing News aranıyor...", flush=True)

    bing_candidates = search_bing(
        title,
        summary,
        cache,
    )

    all_candidates = (
        gdelt_candidates + bing_candidates
    )

    unique = {}

    for item in sorted(
        all_candidates,
        key=lambda value: value.get(
            "relevance_score", 0
        ),
        reverse=True,
    ):
        url = canonical_url(item.get("url", ""))
        host = host_of(url)
        key = publisher_key(url)

        if (
            not url
            or not key
            or is_non_publisher_host(host)
        ):
            continue

        if original_host and key == original_host:
            continue

        if key in unique:
            continue

        item["url"] = url
        item["domain"] = host
        item["publisher"] = host

        unique[key] = item

        if len(unique) >= MAX_CANDIDATES_PER_TOPIC:
            break

    sources = list(unique.values())

    check_count = min(
        len(sources),
        MAX_LINK_CHECKS_PER_TOPIC,
    )

    def check_source(index_and_item):
        index, item = index_and_item

        state, http_status, final_url = (
            check_link_details(item["url"])
        )

        item["link_status"] = state
        item["http_status"] = http_status
        item["checked_at"] = now_iso()
        item["final_url"] = final_url

        # topic_selection şemasıyla uyumlu bağlantı alanı.
        if state == "accessible":
            item["link_check"] = "ok"
        elif state in {"unavailable", "aggregator_redirect"}:
            item["link_check"] = "failed"
        else:
            item["link_check"] = "unchecked"

        final_host = host_of(final_url)

        if (
            final_url
            and is_non_publisher_host(final_host)
        ):
            item["link_status"] = "aggregator_redirect"
            item["link_check"] = "failed"
            item["redirected_to_domain"] = final_host

        elif final_url and publisher_key(final_url):
            item["url"] = final_url
            item["domain"] = final_host
            item["publisher"] = final_host

        # Erişilebilirlik, güvenilirlik veya iddia doğrulaması değildir.
        item["source_status"] = "unverified"
        item["claim_supported"] = ""
        item["reliability_status"] = "not_reviewed"
        item["claim_verification_status"] = "not_reviewed"

        return index, item

    with ThreadPoolExecutor(
        max_workers=MAX_WORKERS
    ) as executor:
        checked = list(
            executor.map(
                check_source,
                enumerate(
                    sources[:MAX_LINK_CHECKS_PER_TOPIC],
                    1,
                ),
            )
        )

    for index, item in checked:
        print(
            f"    Kaynak {index}/{check_count}: "
            f"{item['publisher']} - "
            f"{item['link_status']}",
            flush=True,
        )

    # RSS keşif kaynağının bağlantısı ayrı kontrol edilir.
    original_meta = topic.get("original_source", {})

    if not isinstance(original_meta, dict):
        original_meta = {}

    original_meta = dict(original_meta)

    original_meta.update({
        "url": original_url,
        "domain": host_of(original_url),
        "source_type": "rss_discovery",
        "source_status": "unverified",
        "claim_supported": "",
        "link_check": "unchecked",
    })

    if original_url:
        state, http_status, final_url = (
            check_link_details(original_url)
        )

        original_meta.update({
            "link_status": state,
            "http_status": http_status,
            "checked_at": now_iso(),
        })

        if state == "accessible":
            original_meta["link_check"] = "ok"
        elif state == "unavailable":
            original_meta["link_check"] = "failed"
        else:
            original_meta["link_check"] = "unchecked"

        if final_url:
            original_meta["final_url"] = final_url

    # Yönlendirme sonrası aynı yayıncıya giden kayıtları tekrar ayıkla.
    final_unique = {}

    for item in sources:
        key = publisher_key(item.get("url", ""))

        if key and key not in final_unique:
            final_unique[key] = item

    sources = list(final_unique.values())

    accessible = [
        source
        for source in sources
        if source.get("link_status") == "accessible"
    ]

    blocked = [
        source
        for source in sources
        if source.get("link_status") in {
            "blocked",
            "unknown",
            "aggregator_redirect",
        }
    ]

    for index, item in enumerate(sources):
        overlaps = [
            _headline_overlap(
                item.get("title", ""),
                other.get("title", ""),
            )
            for other_index, other in enumerate(sources)
            if other_index != index
        ]

        item["syndication_risk"] = (
            "possible"
            if any(score >= 0.78 for score in overlaps)
            else "not_obvious_from_headline"
        )

        item["independence_status"] = (
            "distinct_publisher_domain_candidate_"
            "manual_editorial_check_required"
        )

        item["ownership_check"] = "not_checked"
        item["syndication_check"] = "not_confirmed"

    result = dict(topic)

    result["original_source"] = original_meta

    result["link_status"] = original_meta.get(
        "link_status",
        "not_checked",
    )

    result["checked_at"] = original_meta.get(
        "checked_at",
        now_iso(),
    )

    result["independent_sources"] = sources

    result["independent_source_candidate_count"] = len(
        sources
    )

    result["accessible_source_candidate_count"] = len(
        accessible
    )

    result["blocked_source_candidate_count"] = len(
        blocked
    )

    result["source_independence_status"] = (
        "not_confirmed_manual_editorial_review_required"
    )

    # Bu alanlar hiçbir koşulda otomatik olarak onaylanmaz.
    result["source_reliability_status"] = "not_reviewed"
    result["claim_verification_status"] = "not_reviewed"

    if accessible:
        result["source_verification_status"] = (
            "one_or_more_accessible_source_candidates"
        )

    elif sources:
        result["source_verification_status"] = (
            "candidates_found_manual_access_check_needed"
        )

    else:
        result["source_verification_status"] = (
            "no_independent_candidates_found"
        )

    result["source_search_providers"] = [
        "GDELT DOC 2.0",
        "Bing News RSS",
    ]

    result["source_search_checked_at"] = now_iso()

    result["editorial_review_required"] = True

    return result


def main() -> int:
    DATA.mkdir(parents=True, exist_ok=True)

    if not INPUT.exists():
        print(
            f"ERROR: Input file not found: {INPUT}",
            file=sys.stderr,
        )
        return 2

    try:
        raw = load_json(INPUT, None)

    except RuntimeError as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        return 2

    wrapped = (
        isinstance(raw, dict)
        and isinstance(raw.get("topics"), list)
    )

    topics = raw["topics"] if wrapped else raw

    if not isinstance(topics, list):
        print(
            "ERROR: discovered_topics.json must be a list "
            "or an object with a topics list",
            file=sys.stderr,
        )
        return 2

    try:
        cache = load_json(CACHE_FILE, {})

    except RuntimeError as exc:
        print(
            f"WARNING: Cache okunamadı, boş cache kullanılacak: {exc}",
            flush=True,
        )
        cache = {}

    if not isinstance(cache, dict):
        cache = {}

    output = []
    total = len(topics)

    for index, topic in enumerate(topics, 1):
        if not isinstance(topic, dict):
            print(
                f"[{index}/{total}] Geçersiz kayıt atlandı.",
                flush=True,
            )
            continue

        print(
            f"\n[{index}/{total}] Kaynak aranıyor: "
            f"{topic.get('title', 'Başlıksız')}",
            flush=True,
        )

        try:
            output.append(
                process_topic(topic, cache)
            )

        except Exception as exc:
            failed = dict(topic)

            failed.update({
                "independent_sources": [],
                "independent_source_candidate_count": 0,
                "accessible_source_candidate_count": 0,
                "blocked_source_candidate_count": 0,
                "source_verification_status": "search_error",
                "source_search_error": str(exc),
                "source_reliability_status": "not_reviewed",
                "claim_verification_status": "not_reviewed",
                "source_independence_status": (
                    "not_confirmed_manual_editorial_review_required"
                ),
                "editorial_review_required": True,
            })

            output.append(failed)

            print(
                f"    HATA: {exc}",
                flush=True,
            )

        try:
            save_json(CACHE_FILE, cache)

        except OSError as exc:
            print(
                f"    CACHE KAYIT HATASI: {exc}",
                flush=True,
            )

    final_data = (
        {"topics": output}
        if wrapped
        else output
    )

    try:
        save_json(OUTPUT, final_data)

    except OSError as exc:
        print(
            f"ERROR: Output kaydedilemedi: {exc}",
            file=sys.stderr,
        )
        return 1

    counts = {}

    for item in output:
        state = item.get(
            "source_verification_status",
            "unknown",
        )

        counts[state] = counts.get(state, 0) + 1

    print("\n" + "=" * 55)
    print("KAYNAK ADAYI ARAMASI TAMAMLANDI")
    print("=" * 55)

    print(f"İşlenen konu: {len(output)}")

    for state, count in sorted(counts.items()):
        print(f"- {state}: {count}")

    print(f"\nÇıktı: {OUTPUT}")
    print(f"Cache: {CACHE_FILE}")

    print("\nDOĞRULAMA GÜVENLİK NOTU:")
    print("- Arama sonucu doğrulanmış kanıt değildir.")
    print("- Açılan bağlantı güvenilir kaynak anlamına gelmez.")
    print("- Farklı alan adları bağımsız yayıncı olduklarını kanıtlamaz.")
    print("- Sahiplik ve sendikasyon kontrolü editör tarafından yapılır.")
    print("- Hiçbir kaynak otomatik olarak iddiayı doğrulamaz.")
    print("- Nihai kaynak onayı insan incelemesine bağlıdır.")

    return 0


if __name__ == "__main__":
    raise SystemExit(main())

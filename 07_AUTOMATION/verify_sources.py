
"""Find independent reporting for discovered topics.

Input : 07_AUTOMATION/data/discovered_topics.json (list or {"topics": [...]})
Output: 07_AUTOMATION/data/verified_topics.json (same list shape as input)
Cache : 07_AUTOMATION/data/source_search_cache.json

Discovery uses GDELT DOC 2.0 and Bing News RSS.
Search engines and aggregators are never counted as publishers.
Bing redirect URLs must resolve to a direct publisher URL.
A candidate is never marked fact-verified automatically.
Different publisher domains are required.
"""
from __future__ import annotations

import base64
import hashlib
import json
import re
import sys
import time
import xml.etree.ElementTree as ET
from datetime import datetime, timezone
from pathlib import Path
from urllib.error import HTTPError, URLError
from urllib.parse import parse_qs, urlencode, urlparse, urlunparse, unquote
from urllib.request import Request, urlopen

HERE = Path(__file__).resolve().parent
DATA = HERE / "data"
INPUT = DATA / "discovered_topics.json"
OUTPUT = DATA / "verified_topics.json"
CACHE_FILE = DATA / "source_search_cache.json"

USER_AGENT = "THE-UNKNOWN-FILES-research-bot/2.0 (source discovery)"
TIMEOUT = 18
MAX_CANDIDATES_PER_TOPIC = 12
MAX_LINK_CHECKS_PER_TOPIC = 6
MIN_MATCH_SCORE = 2
CACHE_TTL_SECONDS = 24 * 60 * 60
GDELT_MIN_INTERVAL = 5.2
_LAST_GDELT_CALL = 0.0

# Search engines, news aggregators and discovery platforms are not publishers.
NON_PUBLISHER_DOMAINS = {
    "bing.com",
    "microsoft.com",
    "google.com",
    "google.co.uk",
    "news.google.com",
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
    "utm_source", "utm_medium", "utm_campaign", "utm_term",
    "utm_content", "utm_name", "gclid", "fbclid", "mc_cid",
    "mc_eid", "ocid", "cvid",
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
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except FileNotFoundError:
        return default


def save_json(path: Path, value) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    temp = path.with_suffix(path.suffix + ".tmp")
    temp.write_text(
        json.dumps(value, ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8",
    )
    temp.replace(path)


def get_url(
    url: str,
    accept: str = "application/json, application/rss+xml, application/xml, text/xml, */*",
    timeout: int = TIMEOUT,
):
    req = Request(
        url,
        headers={"User-Agent": USER_AGENT, "Accept": accept},
    )
    with urlopen(req, timeout=timeout) as response:
        return response.status, response.read(2_500_000).decode(
            "utf-8", "replace"
        )


def cache_read(cache: dict, key: str) -> list[dict] | None:
    record = cache.get(key)
    if not isinstance(record, dict) or not isinstance(record.get("items"), list):
        return None

    try:
        saved = datetime.fromisoformat(
            record["saved_at"].replace("Z", "+00:00")
        )
        age = (datetime.now(timezone.utc) - saved).total_seconds()
    except (KeyError, ValueError, TypeError):
        return None

    return record["items"] if 0 <= age < CACHE_TTL_SECONDS else None


def cache_write(cache: dict, key: str, items: list[dict]) -> None:
    # Empty results are not cached; temporary failures must be retried.
    if items:
        cache[key] = {"saved_at": now_iso(), "items": items}


def norm_words(text: str) -> list[str]:
    text = (text or "").casefold().replace("ı", "i").replace("İ", "i")
    return [
        word
        for word in re.findall(r"[a-z0-9]{3,}", text)
        if word not in STOP and not word.isdigit()
    ]


def terms_for(title: str, summary: str) -> list[str]:
    title_terms = norm_words(title)
    summary_terms = norm_words(summary)
    result = []

    # Prefer distinctive title terms, then add summary terms.
    for word in title_terms + summary_terms:
        if word not in result:
            result.append(word)
        if len(result) == 8:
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
        host = (urlparse(url).hostname or "").lower().rstrip(".")
    except ValueError:
        return ""

    if host.startswith("www."):
        host = host[4:]

    return host


def is_non_publisher_host(host: str) -> bool:
    host = (host or "").lower().rstrip(".")

    if not host:
        return True

    return any(
        host == domain or host.endswith("." + domain)
        for domain in NON_PUBLISHER_DOMAINS
    )


def publisher_key(url: str, publisher: str = "") -> str:
    # Publisher identity comes from the real article hostname,
    # never from a search provider's display-name field.
    host = host_of(url)

    if not host or is_non_publisher_host(host):
        return ""

    parts = host.split(".")

    # Handle common multi-part public suffixes such as bbc.co.uk.
    if (
        len(parts) >= 3
        and parts[-2] in {"co", "com", "org", "gov", "ac", "edu", "net"}
    ):
        return ".".join(parts[-3:])

    return ".".join(parts[-2:]) if len(parts) >= 2 else host


def canonical_url(url: str) -> str:
    """Normalize an article URL without destroying meaningful parameters."""
    try:
        parsed = urlparse((url or "").strip())
    except ValueError:
        return ""

    if parsed.scheme.lower() not in {"http", "https"} or not parsed.hostname:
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

    # Remove only known tracking parameters.
    query_parts = []
    if parsed.query:
        for part in parsed.query.split("&"):
            key = part.split("=", 1)[0].lower()
            if key not in TRACKING_PARAMS:
                query_parts.append(part)

    query = "&".join(query_parts)

    return urlunparse((
        parsed.scheme.lower(),
        netloc,
        parsed.path or "/",
        "",
        query,
        "",
    ))


def _decode_bing_destination(value: str) -> str:
    """Decode common Bing News RSS destination parameter formats."""
    if not value:
        return ""

    value = unquote(value.strip())

    # Bing sometimes prefixes a URL-safe base64 value with "a1".
    if value.startswith("a1"):
        encoded = value[2:]
        try:
            encoded += "=" * (-len(encoded) % 4)
            decoded = base64.urlsafe_b64decode(encoded).decode(
                "utf-8", "replace"
            )
            decoded = unquote(decoded)
            if decoded.startswith(("http://", "https://")):
                return decoded
        except (ValueError, UnicodeDecodeError):
            pass

    if value.startswith(("http://", "https://")):
        return value

    return ""


def extract_bing_destination(url: str) -> str:
    """Extract the real article URL from Bing's apiclick redirect."""
    try:
        parsed = urlparse(url)
        params = parse_qs(parsed.query)
    except ValueError:
        return ""

    if host_of(url) not in {"bing.com", "www.bing.com"}:
        return canonical_url(url)

    # Bing News RSS commonly stores the destination in the "url" parameter.
    for key in ("url", "u", "target", "destination"):
        for value in params.get(key, []):
            destination = _decode_bing_destination(value)
            if destination and not is_non_publisher_host(host_of(destination)):
                return canonical_url(destination)

    return ""


def resolve_bing_url(url: str) -> tuple[str, str]:
    """
    Return (resolved article URL, resolution status).

    A Bing URL is never returned as a publisher article URL.
    """
    if not url:
        return "", "invalid_url"

    host = host_of(url)

    if not is_non_publisher_host(host):
        normalized = canonical_url(url)
        return (normalized, "direct") if normalized else ("", "invalid_url")

    extracted = extract_bing_destination(url)
    if extracted:
        return extracted, "destination_parameter"

    # Fallback: follow the actual HTTP redirect.
    try:
        req = Request(
            url,
            headers={
                "User-Agent": USER_AGENT,
                "Accept": "text/html,application/xhtml+xml,*/*",
                "Range": "bytes=0-2047",
            },
        )
        with urlopen(req, timeout=TIMEOUT) as response:
            final_url = canonical_url(response.geturl())

        if final_url and not is_non_publisher_host(host_of(final_url)):
            return final_url, "http_redirect"

    except HTTPError as exc:
        final_url = canonical_url(exc.geturl() or "")
        if final_url and not is_non_publisher_host(host_of(final_url)):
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

    # Aggregators and search platforms cannot become publishers.
    if is_non_publisher_host(host):
        return None

    key = publisher_key(normalized_url)
    if not key:
        return None

    score = match_score(topic_text, title)
    if score < MIN_MATCH_SCORE:
        return None

    # Use the real hostname as the publisher identity.
    # Provider-supplied labels are not trusted as publisher identities.
    return {
        "url": normalized_url,
        "title": title.strip(),
        "publisher": host,
        "domain": host,
        "provider": provider,
        "relevance_score": score,
        "link_status": "not_checked",
        "redirect_status": "direct",
    }


def search_gdelt(title: str, summary: str, cache: dict) -> list[dict]:
    # v2 intentionally invalidates the old cache containing bad Bing URLs.
    key = "v2:gdelt:" + hashlib.sha1(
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

    found: list[dict] = []

    for query in queries:
        global _LAST_GDELT_CALL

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
            "timespan": "30d",
            "sort": "HybridRel",
        })

        try:
            _, body = get_url(
                "https://api.gdeltproject.org/api/v2/doc/doc?" + params
            )
            payload = json.loads(body)

            for row in payload.get("articles", []):
                article_url = row.get("url", "")
                article_title = row.get("title", "")

                item = candidate(
                    article_url,
                    article_title,
                    row.get("domain", ""),
                    "GDELT",
                    title + " " + summary,
                )

                if item:
                    found.append(item)

            if found:
                break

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


def search_bing(title: str, summary: str, cache: dict) -> list[dict]:
    key = "v2:bing:" + hashlib.sha1(
        (title + "|" + summary).encode()
    ).hexdigest()

    cached = cache_read(cache, key)
    if cached is not None:
        return cached

    terms = terms_for(title, summary)
    if len(terms) < 2:
        return []

    query = " ".join(terms[:6])
    params = urlencode({
        "q": query,
        "format": "rss",
        "setlang": "en-US",
        "cc": "US",
    })

    found: list[dict] = []
    unresolved = 0

    try:
        _, body = get_url(
            "https://www.bing.com/news/search?" + params,
            "application/rss+xml, application/xml, text/xml, */*",
        )

        root = ET.fromstring(body)
        namespaces = {
            "news": "http://schemas.microsoft.com/News/2007/10/News"
        }

        for row in root.findall(".//item"):
            raw_link = (row.findtext("link") or "").strip()
            heading = (row.findtext("title") or "").strip()
            source_label = row.findtext(
                "news:Source",
                default="",
                namespaces=namespaces,
            ).strip()

            if not raw_link or not heading:
                continue

            resolved_url, resolution_status = resolve_bing_url(raw_link)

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

            if item:
                item["redirect_status"] = resolution_status
                found.append(item)

    except (
        HTTPError,
        URLError,
        TimeoutError,
        OSError,
        ET.ParseError,
        ValueError,
    ):
        pass

    # Preserve diagnostics without counting unresolved redirects as sources.
    for item in found:
        item["unresolved_bing_redirects_in_search"] = unresolved

    cache_write(cache, key, found)
    return found


def check_link_details(url: str) -> tuple[str, int | None, str]:
    """
    Check a URL and return:
    (status, HTTP status code, final redirected URL).
    """
    for method in ("HEAD", "GET"):
        try:
            headers = {
                "User-Agent": USER_AGENT,
                "Accept": "text/html,application/xhtml+xml,*/*",
            }

            if method == "GET":
                headers["Range"] = "bytes=0-2047"

            req = Request(url, headers=headers, method=method)

            with urlopen(req, timeout=TIMEOUT) as response:
                code = response.status
                final_url = canonical_url(response.geturl())

                if 200 <= code < 400:
                    return "accessible", code, final_url

                return "unavailable", code, final_url

        except HTTPError as exc:
            final_url = canonical_url(exc.geturl() or url)

            if exc.code == 403 and method == "HEAD":
                continue

            if exc.code in (403, 429):
                return "blocked", exc.code, final_url

            if method == "HEAD" and exc.code in (400, 405, 501):
                continue

            if 500 <= exc.code <= 599:
                return "unknown", exc.code, final_url

            return "unavailable", exc.code, final_url

        except (URLError, TimeoutError, OSError, ValueError):
            if method == "HEAD":
                continue

            return "unknown", None, url

    return "unknown", None, url


def check_link(url: str) -> tuple[str, int | None]:
    """Backward-compatible wrapper."""
    status, http_status, _ = check_link_details(url)
    return status, http_status


def _headline_overlap(a: str, b: str) -> float:
    words_a = set(norm_words(a))
    words_b = set(norm_words(b))

    if not words_a or not words_b:
        return 0.0

    return len(words_a & words_b) / len(words_a | words_b)


def process_topic(topic: dict, cache: dict) -> dict:
    title = str(topic.get("title", "")).strip()
    summary = str(
        topic.get("summary", topic.get("description", ""))
    ).strip()
    original_url = str(topic.get("link", "")).strip()

    original_host = publisher_key(original_url)

    all_candidates = search_gdelt(title, summary, cache)

    # Bing supplements GDELT discovery. It is not itself a publisher.
    if len(all_candidates) < 4:
        all_candidates.extend(search_bing(title, summary, cache))

    # First deduplicate by the actual publisher domain.
    unique: dict[str, dict] = {}

    for item in sorted(
        all_candidates,
        key=lambda value: value.get("relevance_score", 0),
        reverse=True,
    ):
        url = canonical_url(item.get("url", ""))
        host = host_of(url)
        key = publisher_key(url)

        if not url or not key:
            continue

        if is_non_publisher_host(host):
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

    # Check a limited number of direct publisher URLs.
    checked_sources = []
    for item in sources[:MAX_LINK_CHECKS_PER_TOPIC]:
        state, http_status, final_url = check_link_details(item["url"])

        item["link_status"] = state
        item["http_status"] = http_status
        item["checked_at"] = now_iso()

        final_host = host_of(final_url)

        # A redirect to an aggregator/search engine is not a publisher source.
        if final_url and is_non_publisher_host(final_host):
            item["link_status"] = "aggregator_redirect"
            item["redirected_to_domain"] = final_host

        elif final_url and publisher_key(final_url):
            item["url"] = final_url
            item["domain"] = final_host
            item["publisher"] = final_host

        checked_sources.append(item)
        time.sleep(0.15)

    # Deduplicate again after redirects, because different URLs may lead
    # to the same final publisher.
    final_unique: dict[str, dict] = {}

    for item in sources:
        key = publisher_key(item.get("url", ""))

        if not key:
            continue

        if key not in final_unique:
            final_unique[key] = item

    sources = list(final_unique.values())

    accessible = [
        source for source in sources
        if source.get("link_status") == "accessible"
    ]

    blocked = [
        source for source in sources
        if source.get("link_status") in {
            "blocked", "unknown", "aggregator_redirect"
        }
    ]

    # Similar headlines can indicate syndicated reporting.
    # This is a warning for human review, not automatic fact verification.
    for index, item in enumerate(sources):
        risks = [
            _headline_overlap(
                item.get("title", ""),
                other.get("title", ""),
            )
            for other_index, other in enumerate(sources)
            if other_index != index
        ]

        item["syndication_risk"] = (
            "possible"
            if any(score >= 0.78 for score in risks)
            else "not_obvious_from_headline"
        )

        item["independence_status"] = (
            "distinct_publisher_domain_candidate_manual_editorial_check_required"
        )

    result = dict(topic)

    original_meta = topic.get("original_source", {})
    if not isinstance(original_meta, dict):
        original_meta = {}

    original_meta = dict(original_meta)
    original_meta.update({
        "url": original_url,
        "domain": host_of(original_url),
    })

    if original_url:
        state, http_status, final_url = check_link_details(original_url)

        original_meta.update({
            "link_status": state,
            "http_status": http_status,
            "checked_at": now_iso(),
        })

        if final_url:
            original_meta["final_url"] = final_url

    result["original_source"] = original_meta

    result["link_status"] = original_meta.get(
        "link_status", "not_checked"
    )
    result["checked_at"] = original_meta.get(
        "checked_at", now_iso()
    )

    result["independent_sources"] = sources
    result["independent_source_candidate_count"] = len(sources)
    result["accessible_source_candidate_count"] = len(accessible)
    result["blocked_source_candidate_count"] = len(blocked)

    result["source_independence_status"] = (
        "not_confirmed_manual_editorial_review_required"
    )

    if len(accessible) >= 2:
        result["source_verification_status"] = (
            "two_or_more_accessible_source_candidates"
        )
    elif len(sources) >= 2:
        result["source_verification_status"] = (
            "candidates_found_manual_access_check_needed"
        )
    elif sources:
        result["source_verification_status"] = (
            "only_one_independent_candidate"
        )
    else:
        result["source_verification_status"] = (
            "no_independent_candidates_found"
        )

    result["source_reliability_status"] = "not_reviewed"
    result["claim_verification_status"] = "not_reviewed"
    result["source_search_providers"] = [
        "GDELT DOC 2.0",
        "Bing News RSS",
    ]
    result["source_search_checked_at"] = now_iso()

    return result


def main() -> int:
    DATA.mkdir(parents=True, exist_ok=True)

    if not INPUT.exists():
        print(
            f"ERROR: Input file not found: {INPUT}",
            file=sys.stderr,
        )
        return 2

    raw = load_json(INPUT, [])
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

    cache = load_json(CACHE_FILE, {})
    if not isinstance(cache, dict):
        cache = {}

    output = []
    total = len(topics)

    for index, topic in enumerate(topics, 1):
        if not isinstance(topic, dict):
            continue

        print(
            f"[{index}/{total}] Kaynak aranıyor: "
            f"{topic.get('title', 'Başlıksız')}",
            flush=True,
        )

        try:
            output.append(process_topic(topic, cache))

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
            })
            output.append(failed)

        save_json(CACHE_FILE, cache)

    save_json(
        OUTPUT,
        {"topics": output} if wrapped else output,
    )

    counts = {}
    for item in output:
        state = item.get("source_verification_status", "unknown")
        counts[state] = counts.get(state, 0) + 1

    print(f"\nTamamlandı: {len(output)} konu işlendi.")

    for state, count in sorted(counts.items()):
        print(f"- {state}: {count}")

    print(f"Çıktı: {OUTPUT}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

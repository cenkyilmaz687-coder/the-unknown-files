"""Find independent reporting for discovered topics.

Input : 07_AUTOMATION/data/discovered_topics.json (list or {"topics": [...]})
Output: 07_AUTOMATION/data/verified_topics.json (same list shape as input)
Cache : 07_AUTOMATION/data/source_search_cache.json

Discovery uses GDELT DOC 2.0 and Bing News RSS. A candidate is never marked
fact-verified automatically. Different publisher domains are required.
"""
from __future__ import annotations

import hashlib
import json
import re
import sys
import time
import xml.etree.ElementTree as ET
from datetime import datetime, timezone
from pathlib import Path
from urllib.error import HTTPError, URLError
from urllib.parse import urlencode, urlparse
from urllib.request import Request, urlopen

HERE = Path(__file__).resolve().parent
DATA = HERE / "data"
INPUT = DATA / "discovered_topics.json"
OUTPUT = DATA / "verified_topics.json"
CACHE_FILE = DATA / "source_search_cache.json"
USER_AGENT = "THE-UNKNOWN-FILES-research-bot/1.0 (source discovery; contact: project owner)"
TIMEOUT = 18
MAX_CANDIDATES_PER_TOPIC = 12
MIN_MATCH_SCORE = 2
CACHE_TTL_SECONDS = 24 * 60 * 60
GDELT_MIN_INTERVAL = 5.2
_LAST_GDELT_CALL = 0.0
STOP = set("the a an and or of in on for to from with by as at is are was were be been this that new how why what who when where into over after before about latest says say could may might their its his her they them we you it has have had did does do not no mystery mysterious strange unexplained unknown discovery discovers discovered scientists scientist study research researchers says said reveals revealed found finds ancient new first second third space earth world reaches reach reached reaching one two latest update updates breakthrough milestone reveals revealed report reports says said could may might now".split())


def now_iso() -> str:
    return datetime.now(timezone.utc).replace(microsecond=0).isoformat().replace("+00:00", "Z")


def load_json(path: Path, default):
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except FileNotFoundError:
        return default


def save_json(path: Path, value) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    temp = path.with_suffix(path.suffix + ".tmp")
    temp.write_text(json.dumps(value, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    temp.replace(path)


def get_url(url: str, accept: str = "application/json, application/rss+xml, application/xml, text/xml, */*", timeout: int = TIMEOUT):
    req = Request(url, headers={"User-Agent": USER_AGENT, "Accept": accept})
    with urlopen(req, timeout=timeout) as response:
        return response.status, response.read(2_500_000).decode("utf-8", "replace")


def cache_read(cache: dict, key: str) -> list[dict] | None:
    record = cache.get(key)
    if not isinstance(record, dict) or not isinstance(record.get("items"), list):
        return None
    try:
        saved = datetime.fromisoformat(record["saved_at"].replace("Z", "+00:00"))
        age = (datetime.now(timezone.utc) - saved).total_seconds()
    except (KeyError, ValueError, TypeError):
        return None
    return record["items"] if 0 <= age < CACHE_TTL_SECONDS else None


def cache_write(cache: dict, key: str, items: list[dict]) -> None:
    # Cache only successful searches. A temporary outage/empty response must be retried.
    if items:
        cache[key] = {"saved_at": now_iso(), "items": items}


def norm_words(text: str) -> list[str]:
    text = (text or "").casefold().replace("ı", "i").replace("İ", "i")
    return [w for w in re.findall(r"[a-z0-9]{3,}", text) if w not in STOP and not w.isdigit()]


def terms_for(title: str, summary: str) -> list[str]:
    # Title terms dominate; summary contributes only a few useful terms.
    title_terms = norm_words(title)
    summary_terms = norm_words(summary)
    out = []
    for word in title_terms + summary_terms:
        if word not in out:
            out.append(word)
        if len(out) == 7:
            break
    return out


def match_score(topic_text: str, candidate_title: str) -> int:
    a, b = set(norm_words(topic_text)), set(norm_words(candidate_title))
    if not a or not b:
        return 0
    overlap = len(a & b)
    # Named entities / distinctive terms carry more value than generic similarity.
    return overlap


def host_of(url: str) -> str:
    host = (urlparse(url).hostname or "").lower().split(":")[0]
    return host[4:] if host.startswith("www.") else host


def publisher_key(url: str, publisher: str = "") -> str:
    host = host_of(url)
    if not host:
        return re.sub(r"[^a-z0-9]", "", (publisher or "").casefold())
    parts = host.split(".")
    if len(parts) >= 3 and parts[-2] in {"co", "com", "org", "gov", "ac", "edu"}:
        return ".".join(parts[-3:])
    return ".".join(parts[-2:]) if len(parts) >= 2 else host


def canonical_url(url: str) -> str:
    p = urlparse(url)
    if p.scheme not in {"http", "https"} or not p.netloc:
        return ""
    return f"{p.scheme}://{p.netloc}{p.path}".rstrip("/")


def candidate(url: str, title: str, publisher: str, provider: str, topic_text: str) -> dict | None:
    url = canonical_url(url)
    if not url or not title:
        return None
    score = match_score(topic_text, title)
    if score < MIN_MATCH_SCORE:
        return None
    return {"url": url, "title": title.strip(), "publisher": (publisher or host_of(url)).strip(),
            "domain": host_of(url), "provider": provider, "relevance_score": score,
            "link_status": "not_checked"}


def search_gdelt(title: str, summary: str, cache: dict) -> list[dict]:
    key = "gdelt:" + hashlib.sha1((title + "|" + summary).encode()).hexdigest()
    cached = cache_read(cache, key)
    if cached is not None:
        return cached
    terms = terms_for(title, summary)
    if len(terms) < 2:
        return []
    # Phrase search first; then a broader AND search if phrase yields no candidates.
    queries = ['"' + " ".join(terms[:3]) + '"', " ".join(terms[:3])]
    found: list[dict] = []
    for q in queries:
        global _LAST_GDELT_CALL
        wait = GDELT_MIN_INTERVAL - (time.monotonic() - _LAST_GDELT_CALL)
        if wait > 0:
            time.sleep(wait)
        _LAST_GDELT_CALL = time.monotonic()
        params = urlencode({"query": q, "mode": "ArtList", "format": "json", "maxrecords": "50", "timespan": "30d", "sort": "HybridRel"})
        try:
            status, body = get_url("https://api.gdeltproject.org/api/v2/doc/doc?" + params)
            payload = json.loads(body)
            for row in payload.get("articles", []):
                item = candidate(row.get("url", ""), row.get("title", ""), row.get("domain", ""), "GDELT", title + " " + summary)
                if item:
                    found.append(item)
            if found:
                break
        except (HTTPError, URLError, TimeoutError, OSError, ValueError, json.JSONDecodeError):
            continue
    cache_write(cache, key, found)
    return found


def search_bing(title: str, summary: str, cache: dict) -> list[dict]:
    key = "bing:" + hashlib.sha1((title + "|" + summary).encode()).hexdigest()
    cached = cache_read(cache, key)
    if cached is not None:
        return cached
    terms = terms_for(title, summary)
    if len(terms) < 2:
        return []
    q = " ".join(terms[:6])
    params = urlencode({"q": q, "format": "rss", "setlang": "en-US", "cc": "US"})
    found: list[dict] = []
    try:
        _, body = get_url("https://www.bing.com/news/search?" + params, "application/rss+xml, application/xml, text/xml, */*")
        root = ET.fromstring(body)
        ns = {"news": "http://schemas.microsoft.com/News/2007/10/News"}
        for row in root.findall(".//item"):
            link = (row.findtext("link") or "").strip()
            heading = (row.findtext("title") or "").strip()
            source = row.findtext("news:Source", default="", namespaces=ns).strip()
            item = candidate(link, heading, source, "Bing News", title + " " + summary)
            if item:
                found.append(item)
    except (HTTPError, URLError, TimeoutError, OSError, ET.ParseError, ValueError):
        pass
    cache_write(cache, key, found)
    return found


def check_link(url: str) -> tuple[str, int | None]:
    # HEAD first; fall back to a tiny ranged GET. Never download full article pages.
    for method in ("HEAD", "GET"):
        try:
            headers = {"User-Agent": USER_AGENT, "Accept": "text/html,application/xhtml+xml,*/*"}
            if method == "GET":
                headers["Range"] = "bytes=0-2047"
            req = Request(url, headers=headers, method=method)
            with urlopen(req, timeout=TIMEOUT) as response:
                code = response.status
                return ("accessible" if 200 <= code < 400 else "unavailable", code)
        except HTTPError as exc:
            if exc.code == 403 and method == "HEAD":
                continue
            if exc.code in (403, 429):
                return "blocked", exc.code
            if method == "HEAD" and exc.code in (400, 405, 501):
                continue
            if 500 <= exc.code <= 599:
                return "unknown", exc.code
            return "unavailable", exc.code
        except (URLError, TimeoutError, OSError, ValueError):
            if method == "HEAD":
                continue
            return "unknown", None
    return "unknown", None


def process_topic(topic: dict, cache: dict) -> dict:
    title = str(topic.get("title", "")).strip()
    summary = str(topic.get("summary", topic.get("description", ""))).strip()
    original_url = str(topic.get("link", "")).strip()
    original_host = publisher_key(original_url, str(topic.get("source", "")))
    all_candidates = search_gdelt(title, summary, cache)
    # Bing is a separate discovery provider and fallback; always run if fewer than 4 results.
    if len(all_candidates) < 4:
        all_candidates.extend(search_bing(title, summary, cache))

    unique: dict[str, dict] = {}
    accepted_titles: list[set[str]] = []
    for item in sorted(all_candidates, key=lambda x: x.get("relevance_score", 0), reverse=True):
        key = publisher_key(item["url"], item["publisher"])
        title_words = set(norm_words(item.get("title", "")))
        if not key or key == original_host or key in unique or not title_words:
            continue
        # Similar headlines may be syndicated; flag them for human review instead
        # of silently discarding a potentially useful second publisher.
        overlap = max((len(title_words & old) / max(1, len(title_words | old)) for old in accepted_titles), default=0.0)
        item["syndication_risk"] = "possible" if overlap >= 0.78 else "not_obvious_from_headline"
        item["independence_status"] = "distinct_publisher_domain_candidate_manual_editorial_check_required"
        unique[key] = item
        accepted_titles.append(title_words)
        if len(unique) >= MAX_CANDIDATES_PER_TOPIC:
            break

    sources = list(unique.values())
    # Probe up to 6 distinct publishers. Keep blocked/unknown candidates visible for human review.
    for item in sources[:6]:
        state, http_status = check_link(item["url"])
        item["link_status"] = state
        item["http_status"] = http_status
        item["checked_at"] = now_iso()
        time.sleep(0.15)

    accessible = [s for s in sources if s["link_status"] == "accessible"]
    blocked = [s for s in sources if s["link_status"] in {"blocked", "unknown"}]
    result = dict(topic)
    original_meta = topic.get("original_source", {})
    if not isinstance(original_meta, dict):
        original_meta = {}
    original_meta = dict(original_meta)
    original_meta.update({"url": original_url, "domain": host_of(original_url)})
    if original_url:
        state, http_status = check_link(original_url)
        original_meta.update({"link_status": state, "http_status": http_status, "checked_at": now_iso()})
    result["original_source"] = original_meta
    # Keep flat fields expected by import_verified_topics.py. Blocked/unknown
    # links stay unchecked there; they must not become false failures.
    result["link_status"] = original_meta.get("link_status", "not_checked")
    result["checked_at"] = original_meta.get("checked_at", now_iso())
    result["independent_sources"] = sources
    result["independent_source_candidate_count"] = len(sources)
    result["accessible_source_candidate_count"] = len(accessible)
    result["blocked_source_candidate_count"] = len(blocked)
    result["source_independence_status"] = "not_confirmed_manual_editorial_review_required"
    if len(accessible) >= 2:
        result["source_verification_status"] = "two_or_more_accessible_source_candidates"
    elif len(sources) >= 2:
        result["source_verification_status"] = "candidates_found_manual_access_check_needed"
    elif sources:
        result["source_verification_status"] = "only_one_independent_candidate"
    else:
        result["source_verification_status"] = "no_independent_candidates_found"
    result["source_reliability_status"] = "not_reviewed"
    result["claim_verification_status"] = "not_reviewed"
    result["source_search_providers"] = ["GDELT DOC 2.0", "Bing News RSS"]
    result["source_search_checked_at"] = now_iso()
    return result


def main() -> int:
    DATA.mkdir(parents=True, exist_ok=True)
    if not INPUT.exists():
        print(f"ERROR: Input file not found: {INPUT}", file=sys.stderr)
        return 2
    raw = load_json(INPUT, [])
    wrapped = isinstance(raw, dict) and isinstance(raw.get("topics"), list)
    topics = raw["topics"] if wrapped else raw
    if not isinstance(topics, list):
        print("ERROR: discovered_topics.json must be a list or an object with a topics list", file=sys.stderr)
        return 2
    cache = load_json(CACHE_FILE, {})
    if not isinstance(cache, dict):
        cache = {}
    output = []
    total = len(topics)
    for index, topic in enumerate(topics, 1):
        if not isinstance(topic, dict):
            continue
        print(f"[{index}/{total}] Kaynak aranıyor: {topic.get('title', 'Başlıksız')}", flush=True)
        try:
            output.append(process_topic(topic, cache))
        except Exception as exc:  # one malformed topic must not destroy the whole run
            failed = dict(topic)
            failed.update({"independent_sources": [], "independent_source_candidate_count": 0,
                           "accessible_source_candidate_count": 0,
                           "source_verification_status": "search_error",
                           "source_search_error": str(exc),
                           "source_reliability_status": "not_reviewed",
                           "claim_verification_status": "not_reviewed"})
            output.append(failed)
        save_json(CACHE_FILE, cache)
    save_json(OUTPUT, {"topics": output} if wrapped else output)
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

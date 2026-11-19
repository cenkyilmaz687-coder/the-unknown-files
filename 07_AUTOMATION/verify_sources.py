
import json
import re
import feedparser

from pathlib import Path
from datetime import datetime, timezone
from urllib.request import Request, urlopen
from urllib.error import URLError, HTTPError
from urllib.parse import quote, urlsplit

BASE_DIR = Path(__file__).resolve().parent
INPUT_FILE = BASE_DIR / "data" / "discovered_topics.json"
OUTPUT_FILE = BASE_DIR / "data" / "verified_topics.json"

MIN_INDEPENDENT_SOURCES = 2
MAX_SEARCH_RESULTS = 10


def normalize_domain(url):
    try:
        domain = urlsplit(url).netloc.lower()
        return domain.removeprefix("www.")
    except (ValueError, AttributeError):
        return ""


def check_link(url):
    if not url:
        return False

    try:
        request = Request(
            url,
            headers={"User-Agent": "Mozilla/5.0"}
        )

        with urlopen(request, timeout=12) as response:
            return 200 <= response.status < 400

    except (URLError, HTTPError, TimeoutError, ValueError):
        return False


def search_independent_sources(title, original_link):
    search_url = (
        "https://news.google.com/rss/search?q="
        + quote('"' + title + '"')
        + "&hl=en-US&gl=US&ceid=US:en"
    )

    original_domain = normalize_domain(original_link)
    candidates = []
    seen_domains = set()

    try:
        request = Request(
            search_url,
            headers={"User-Agent": "Mozilla/5.0"}
        )

        with urlopen(request, timeout=15) as response:
            feed = feedparser.parse(response.read())

        for entry in feed.entries[:MAX_SEARCH_RESULTS]:
            source = entry.get("source", {})

            publisher = str(
                source.get("title", "")
            ).strip()

            publisher_url = str(
                source.get("href", "")
            ).strip()

            article_url = str(
                entry.get("link", "")
            ).strip()

            publisher_domain = normalize_domain(
                publisher_url
            )

            if not publisher or not publisher_domain:
                continue

            if publisher_domain == original_domain:
                continue

            if publisher_domain in seen_domains:
                continue

            seen_domains.add(publisher_domain)

            candidates.append({
                "publisher": publisher,
                "publisher_domain": publisher_domain,
                "publisher_url": publisher_url,
                "article_search_url": article_url,
                "title": str(
                    entry.get("title", "")
                ).strip(),
                "published_at": str(
                    entry.get("published", "")
                ).strip(),
                "link_status": "not_checked",
                "reliability_status": "not_reviewed"
            })

    except (
        URLError,
        HTTPError,
        TimeoutError,
        ValueError
    ) as error:
        print("Google News arama hatası:", error)

    return candidates


def verify_sources():
    if not INPUT_FILE.exists():
        print("HATA: Keşif raporu bulunamadı.")
        return 1

    try:
        topics = json.loads(
            INPUT_FILE.read_text(encoding="utf-8")
        )
    except (json.JSONDecodeError, OSError) as error:
        print("HATA: Keşif dosyası okunamadı:", error)
        return 1

    if not isinstance(topics, list):
        print("HATA: Konu listesi geçersiz.")
        return 1

    verified = []
    seen_links = set()
    seen_titles = set()

    print("\nTHE UNKNOWN FILES - KAYNAK DOĞRULAMA")
    print("=" * 55)

    for topic in topics:
        if not isinstance(topic, dict):
            continue

        link = str(topic.get("link", "")).strip()
        title = str(topic.get("title", "")).strip()

        normalized_link = link.lower().rstrip("/")
        normalized_title = re.sub(
            r"\s+", " ", title.casefold()
        )

        if (
            not normalized_link
            or not normalized_title
            or normalized_link in seen_links
            or normalized_title in seen_titles
        ):
            print("MÜKERRER VEYA GEÇERSİZ KAYIT:", title)
            continue

        seen_links.add(normalized_link)
        seen_titles.add(normalized_title)

        print("\nKONU:", title)

        is_available = check_link(link)

        topic["link_status"] = (
            "accessible" if is_available else "unavailable"
        )

        topic["checked_at"] = datetime.now(
            timezone.utc
        ).isoformat()

        print(
            "MAKALE BAĞLANTISI:",
            topic["link_status"]
        )

        candidates = search_independent_sources(
            title,
            link
        )

        topic["independent_sources"] = candidates
        topic["independent_source_count"] = len(candidates)

        topic["source_verification_status"] = (
            "candidate_review_required"
            if len(candidates) >= MIN_INDEPENDENT_SOURCES
            else "insufficient_candidates"
        )

        print(
            "BAĞIMSIZ KAYNAK ADAYI:",
            len(candidates)
        )

        for candidate in candidates:
            print(
                "-",
                candidate["publisher"],
                "|",
                candidate["publisher_domain"]
            )

        verified.append(topic)

    OUTPUT_FILE.parent.mkdir(
        parents=True,
        exist_ok=True
    )

    OUTPUT_FILE.write_text(
        json.dumps(
            verified,
            ensure_ascii=False,
            indent=4
        ),
        encoding="utf-8"
    )

    accessible = sum(
        1 for topic in verified
        if topic["link_status"] == "accessible"
    )

    enough_candidates = sum(
        1 for topic in verified
        if topic["independent_source_count"]
        >= MIN_INDEPENDENT_SOURCES
    )

    print("\n" + "=" * 55)
    print("TOPLAM KONU:", len(verified))
    print("ERİŞİLEBİLİR MAKALE:", accessible)
    print("İKİ VEYA DAHA FAZLA KAYNAK ADAYI:", enough_candidates)
    print("GERÇEK GÜVENİLİRLİK ONAYI: HENÜZ YAPILMADI")
    print("RAPOR:", OUTPUT_FILE)

    return 0


if __name__ == "__main__":
    raise SystemExit(verify_sources())

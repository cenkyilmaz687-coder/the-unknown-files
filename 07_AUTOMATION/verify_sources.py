
import json
import re
import time
import urllib.error
import urllib.request
from datetime import datetime, timezone
from email.utils import parsedate_to_datetime
from pathlib import Path
from urllib.parse import quote, urlparse

import feedparser


# --------------------------------------------------
# DOSYA YOLLARI
# discover.py ile aynı data klasörünü kullanır.
# --------------------------------------------------

BASE_DIR = Path(__file__).resolve().parent
DATA_DIR = BASE_DIR / "data"

INPUT_FILE = DATA_DIR / "discovered_topics.json"
OUTPUT_FILE = DATA_DIR / "verified_topics.json"

TIMEOUT = 15
USER_AGENT = "Mozilla/5.0 (compatible; TheUnknownFilesResearch/1.0)"


# --------------------------------------------------
# GENEL YARDIMCI FONKSİYONLAR
# --------------------------------------------------

def now_utc():
    return datetime.now(timezone.utc).isoformat()


def clean_text(value):
    return re.sub(r"\s+", " ", str(value or "")).strip()


def normalize_url(url):
    url = clean_text(url)

    if not url:
        return ""

    parsed = urlparse(url)

    if parsed.scheme not in ("http", "https"):
        return ""

    if not parsed.netloc:
        return ""

    return url


def get_domain(url):
    try:
        hostname = urlparse(url).hostname or ""
        return hostname.lower().removeprefix("www.")
    except Exception:
        return ""


# --------------------------------------------------
# BAĞLANTI KONTROLÜ
# --------------------------------------------------

def fetch_url(url):
    if not url:
        return {
            "ok": False,
            "status_code": None,
            "final_url": "",
            "error": "Geçerli URL bulunamadı."
        }

    request = urllib.request.Request(
        url,
        headers={"User-Agent": USER_AGENT}
    )

    try:
        with urllib.request.urlopen(
            request,
            timeout=TIMEOUT
        ) as response:

            status = response.status
            final_url = normalize_url(response.geturl())

            return {
                "ok": 200 <= status < 400,
                "status_code": status,
                "final_url": final_url,
                "error": None
            }

    except urllib.error.HTTPError as error:
        return {
            "ok": False,
            "status_code": error.code,
            "final_url": normalize_url(error.geturl() or url),
            "error": str(error)
        }

    except Exception as error:
        return {
            "ok": False,
            "status_code": None,
            "final_url": "",
            "error": str(error)
        }


# --------------------------------------------------
# GOOGLE NEWS BAĞLANTISINI ÇÖZME
# --------------------------------------------------

def resolve_google_news_link(url):
    url = normalize_url(url)

    if not url:
        return ""

    if "news.google.com" not in get_domain(url):
        return url

    result = fetch_url(url)
    final_url = result.get("final_url", "")

    if (
        final_url
        and "news.google.com" not in get_domain(final_url)
    ):
        return final_url

    return ""


# --------------------------------------------------
# BAĞIMSIZ KAYNAK ADAYLARINI BULMA
# --------------------------------------------------

def search_independent_sources(title, original_domain):
    query = quote(f'"{title}"')

    rss_url = (
        "https://news.google.com/rss/search"
        f"?q={query}&hl=en-US&gl=US&ceid=US:en"
    )

    feed = feedparser.parse(rss_url)

    candidates = []
    seen_domains = set()

    for entry in feed.entries[:15]:

        candidate_title = clean_text(
            entry.get("title")
        )

        google_link = normalize_url(
            entry.get("link")
        )

        if not google_link:
            continue

        article_url = resolve_google_news_link(
            google_link
        )

        if not article_url:
            continue

        domain = get_domain(article_url)

        if not domain:
            continue

        if domain == original_domain:
            continue

        if domain in seen_domains:
            continue

        seen_domains.add(domain)

        published = entry.get("published", "")
        published_at = None

        if published:
            try:
                published_at = parsedate_to_datetime(
                    published
                ).isoformat()
            except Exception:
                published_at = published

        candidates.append({
            "title": candidate_title,
            "publisher_domain": domain,
            "article_url": article_url,
            "published_at": published_at,
            "link_status": "not_checked",
            "reliability_status": "not_reviewed",
            "independence_status": "not_reviewed"
        })

        if len(candidates) >= 5:
            break

    return candidates


# --------------------------------------------------
# TEK BİR KONUYU DOĞRULAMA
# --------------------------------------------------

def verify_topic(topic):
    title = clean_text(topic.get("title"))
    original_url = normalize_url(
        topic.get("link")
    )

    original_domain = get_domain(original_url)

    original_check = fetch_url(original_url)

    candidates = []

    if title:
        candidates = search_independent_sources(
            title,
            original_domain
        )

    checked_candidates = []

    for candidate in candidates:

        check = fetch_url(
            candidate["article_url"]
        )

        candidate["link_status"] = (
            "accessible" if check["ok"] else "unavailable"
        )

        candidate["http_status"] = check["status_code"]
        candidate["checked_at"] = now_utc()

        checked_candidates.append(candidate)

        time.sleep(0.3)

    accessible_candidates = [
        item
        for item in checked_candidates
        if item["link_status"] == "accessible"
    ]

    topic["original_source"] = {
        "url": original_url,
        "domain": original_domain,
        "link_status": (
            "accessible" if original_check["ok"]
            else "unavailable"
        ),
        "http_status": original_check["status_code"],
        "checked_at": now_utc()
    }

    topic["independent_sources"] = checked_candidates

    topic["independent_source_candidate_count"] = len(
        checked_candidates
    )

    topic["accessible_source_candidate_count"] = len(
        accessible_candidates
    )

    topic["source_verification_status"] = (
        "candidate_review_required"
        if len(accessible_candidates) >= 2
        else "insufficient_candidates"
    )

    topic["source_reliability_status"] = "not_reviewed"
    topic["claim_verification_status"] = "not_reviewed"

    return topic


# --------------------------------------------------
# ANA ÇALIŞMA
# --------------------------------------------------

def main():

    print("THE UNKNOWN FILES - SOURCE VERIFICATION")
    print("---------------------------------------")
    print(f"Girdi: {INPUT_FILE}")
    print(f"Çıktı: {OUTPUT_FILE}")

    if not INPUT_FILE.is_file():
        print("\nHATA: discovered_topics.json bulunamadı.")
        print(f"Beklenen konum: {INPUT_FILE}")
        return 1

    try:
        with INPUT_FILE.open(
            "r",
            encoding="utf-8"
        ) as file:
            data = json.load(file)

    except Exception as error:
        print(f"\nHATA: JSON okunamadı: {error}")
        return 1

    if isinstance(data, list):
        topics = data

    elif isinstance(data, dict):
        topics = data.get("topics", [])

    else:
        print("\nHATA: JSON biçimi geçersiz.")
        return 1

    if not isinstance(topics, list):
        print("\nHATA: topics alanı liste değil.")
        return 1

    if not topics:
        print("\nHATA: İşlenecek konu bulunamadı.")
        return 1

    results = []

    for index, topic in enumerate(topics, start=1):

        if not isinstance(topic, dict):
            print(f"Uyarı: {index}. kayıt atlandı.")
            continue

        try:
            result = verify_topic(topic)
            results.append(result)

            print(
                f"[{index}/{len(topics)}] "
                f"{topic.get('title', 'Başlıksız konu')}"
            )

        except Exception as error:

            topic["source_verification_status"] = (
                "verification_error"
            )

            topic["verification_error"] = str(error)

            results.append(topic)

            print(
                f"[{index}/{len(topics)}] "
                f"İşlem hatası: {error}"
            )

    if not results:
        print("\nHATA: Hiçbir konu işlenemedi.")
        return 1

    DATA_DIR.mkdir(
        parents=True,
        exist_ok=True
    )

    try:
        with OUTPUT_FILE.open(
            "w",
            encoding="utf-8"
        ) as file:

            json.dump(
                results,
                file,
                ensure_ascii=False,
                indent=2
            )

    except Exception as error:
        print(f"\nHATA: Çıktı kaydedilemedi: {error}")
        return 1

    print("\n---------------------------------------")
    print(f"İşlenen konu: {len(results)}")
    print(f"Sonuç dosyası: {OUTPUT_FILE}")
    print("İşlem tamamlandı.")

    return 0


if __name__ == "__main__":
    raise SystemExit(main())

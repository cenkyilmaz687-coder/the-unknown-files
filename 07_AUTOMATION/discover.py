
import feedparser
import json
import re
import html
from pathlib import Path
from datetime import datetime, timezone
from urllib.parse import urlsplit, urlunsplit

BASE_DIR = Path(__file__).resolve().parent
DATA_DIR = BASE_DIR / "data"
DATA_DIR.mkdir(parents=True, exist_ok=True)

OUTPUT_FILE = DATA_DIR / "discovered_topics.json"

RSS_SOURCES = [
    "https://www.sciencedaily.com/rss/strange_science.xml",
    "https://www.livescience.com/feeds/all",
    "https://phys.org/rss-feed/",
]

KEYWORDS = [
    "mystery", "mysterious", "discovery",
    "unexplained", "space", "ancient",
    "archaeology", "unknown", "missing",
    "lost civilization", "scientific mystery",
    "strange", "enigmatic", "universe",
    "extraterrestrial", "historical mystery",
]

MAX_ENTRIES_PER_SOURCE = 50


def clean_text(value):
    value = html.unescape(str(value or ""))
    value = re.sub(r"<[^>]+>", " ", value)
    value = re.sub(r"\s+", " ", value)
    return value.strip()


def normalize_link(url):
    if not url:
        return ""

    try:
        parts = urlsplit(url.strip())

        if parts.scheme not in ("http", "https") or not parts.netloc:
            return ""

        return urlunsplit((
            parts.scheme.lower(),
            parts.netloc.lower(),
            parts.path.rstrip("/"),
            parts.query,
            ""
        ))
    except ValueError:
        return ""


def discover_topics():
    topics = []
    seen_links = set()
    seen_titles = set()

    print("\nTHE UNKNOWN FILES - KONU KEŞİF SİSTEMİ")
    print("=" * 50)

    for source_url in RSS_SOURCES:
        print(f"\nRSS kaynağı taranıyor: {source_url}")

        try:
            feed = feedparser.parse(source_url)

            if feed.bozo:
                print("UYARI: RSS akışında biçim veya bağlantı sorunu var.")

            feed_title = clean_text(
                feed.feed.get("title", source_url)
            )

            for entry in feed.entries[:MAX_ENTRIES_PER_SOURCE]:
                title = clean_text(entry.get("title", ""))
                summary = clean_text(
                    entry.get("summary", "")
                    or entry.get("description", "")
                )

                article_link = normalize_link(
                    entry.get("link", "")
                )

                if not title or not article_link:
                    continue

                searchable_text = (
                    title + " " + summary
                ).lower()

                if not any(
                    keyword in searchable_text
                    for keyword in KEYWORDS
                ):
                    continue

                normalized_title = title.casefold()

                if (
                    article_link in seen_links
                    or normalized_title in seen_titles
                ):
                    print("MÜKERRER KAYIT ATLANDI:", title)
                    continue

                seen_links.add(article_link)
                seen_titles.add(normalized_title)

                published = (
                    entry.get("published")
                    or entry.get("updated")
                    or ""
                )

                topics.append({
                    "title": title,
                    "summary": summary[:1000],
                    "source": feed_title,
                    "feed_source": source_url,
                    "link": article_link,
                    "published_at": published,
                    "discovered_at": datetime.now(
                        timezone.utc
                    ).isoformat(),
                })

                print("KONU BULUNDU:", title)

        except Exception as error:
            print("KAYNAK HATASI:", source_url, error)

    OUTPUT_FILE.write_text(
        json.dumps(
            topics,
            ensure_ascii=False,
            indent=4
        ),
        encoding="utf-8"
    )

    print("\n" + "=" * 50)
    print("TOPLAM BULUNAN KONU:", len(topics))
    print("TARANAN RSS KAYNAĞI:", len(RSS_SOURCES))
    print("RAPOR:", OUTPUT_FILE)

    return 0


if __name__ == "__main__":
    raise SystemExit(discover_topics())

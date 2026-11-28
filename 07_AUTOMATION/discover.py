
import feedparser
import json
import re
import html
import os

from pathlib import Path
from datetime import datetime, timezone
from urllib.parse import urlsplit, urlunsplit


BASE_DIR = Path(__file__).resolve().parent
DATA_DIR = BASE_DIR / "data"

OUTPUT_FILE = DATA_DIR / "discovered_topics.json"

RSS_SOURCES = [
    "https://www.sciencedaily.com/rss/strange_science.xml",
    "https://www.livescience.com/feeds/all",
    "https://phys.org/rss-feed/",
]

KEYWORDS = [
    "mystery",
    "mysterious",
    "discovery",
    "unexplained",
    "space",
    "ancient",
    "archaeology",
    "unknown",
    "missing",
    "lost civilization",
    "scientific mystery",
    "strange",
    "enigmatic",
    "universe",
    "extraterrestrial",
    "historical mystery",
]

RSS_CLAIM_NOTICE = (
    "RSS keşif kaydı; bağımsız kanıt değildir. "
    "Tek başına temel iddiayı doğrulamaz."
)


def clean_text(value):
    value = html.unescape(str(value or ""))
    value = re.sub(r"<[^>]+>", " ", value)
    value = re.sub(r"\s+", " ", value)
    return value.strip()


def normalize_link(url):
    if not url:
        return ""

    try:
        parts = urlsplit(str(url).strip())

        if parts.scheme.lower() not in ("http", "https"):
            return ""

        if not parts.netloc:
            return ""

        return urlunsplit((
            parts.scheme.lower(),
            parts.netloc.lower(),
            parts.path.rstrip("/"),
            parts.query,
            "",
        ))

    except (ValueError, TypeError):
        return ""


def load_existing_topics():
    """
    Önceki keşif kayıtlarını korur.
    Dosya bozuksa mevcut verinin üzerine yazmaz.
    """
    if not OUTPUT_FILE.exists():
        return []

    try:
        data = json.loads(
            OUTPUT_FILE.read_text(encoding="utf-8")
        )

    except (json.JSONDecodeError, OSError) as error:
        raise RuntimeError(
            f"Mevcut keşif dosyası okunamadı: {error}"
        ) from error

    if not isinstance(data, list):
        raise RuntimeError(
            "discovered_topics.json bir liste olmalıdır."
        )

    return [
        item
        for item in data
        if isinstance(item, dict)
    ]


def save_topics(topics):
    """
    Verileri geçici dosyaya yazar ve güvenli biçimde değiştirir.
    """
    DATA_DIR.mkdir(parents=True, exist_ok=True)

    temporary_file = OUTPUT_FILE.with_suffix(".json.tmp")

    try:
        temporary_file.write_text(
            json.dumps(
                topics,
                ensure_ascii=False,
                indent=4,
            ),
            encoding="utf-8",
        )

        os.replace(temporary_file, OUTPUT_FILE)

    except OSError:
        if temporary_file.exists():
            temporary_file.unlink()
        raise


def get_existing_keys(topics):
    links = set()
    titles = set()

    for topic in topics:
        link = normalize_link(topic.get("link", ""))

        title = clean_text(
            topic.get("title", "")
        ).casefold()

        if link:
            links.add(link)

        if title:
            titles.add(title)

    return links, titles


def discover_topics():
    DATA_DIR.mkdir(parents=True, exist_ok=True)

    topics = load_existing_topics()

    seen_links, seen_titles = get_existing_keys(topics)

    initial_count = len(topics)
    newly_discovered = 0
    source_errors = []

    print("\nTHE UNKNOWN FILES - KONU KEŞİF SİSTEMİ")
    print("=" * 55)

    print("Keşif sınırı: YOK")
    print("RSS kayıtları: DOĞRULANMAMIŞ ADAY")
    print("Bağımsız kanıt olarak kabul: HAYIR")
    print(f"Önceki kayıt sayısı: {initial_count}")

    for source_url in RSS_SOURCES:
        print(f"\nRSS kaynağı taranıyor: {source_url}")

        try:
            feed = feedparser.parse(source_url)

            if getattr(feed, "bozo", False):
                print(
                    "[UYARI] RSS akışında biçim veya "
                    "bağlantı sorunu var."
                )

            feed_title = clean_text(
                feed.feed.get("title", source_url)
            )

            entries = feed.entries

            print(
                f"Akışta bulunan kayıt sayısı: {len(entries)}"
            )

            for entry in entries:
                title = clean_text(
                    entry.get("title", "")
                )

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
                ).casefold()

                if not any(
                    keyword.casefold() in searchable_text
                    for keyword in KEYWORDS
                ):
                    continue

                normalized_title = title.casefold()

                if (
                    article_link in seen_links
                    or normalized_title in seen_titles
                ):
                    continue

                published = (
                    entry.get("published")
                    or entry.get("updated")
                    or ""
                )

                discovered_at = datetime.now(
                    timezone.utc
                ).isoformat()

                topic = {
                    "title": title,
                    "summary": summary[:1000],
                    "source": feed_title,
                    "feed_source": source_url,
                    "link": article_link,
                    "published_at": published,
                    "discovered_at": discovered_at,

                    # RSS yalnızca keşif amacıyla kullanılır.
                    "source_type": "rss_discovery",
                    "claim_supported": RSS_CLAIM_NOTICE,
                    "link_check": "unchecked",
                    "source_status": "unverified",
                    "status": "research_needed",
                }

                topics.append(topic)

                seen_links.add(article_link)
                seen_titles.add(normalized_title)

                newly_discovered += 1

                print("[YENİ ADAY]", title)

        except Exception as error:
            message = (
                f"{source_url}: "
                f"{type(error).__name__}: {error}"
            )

            source_errors.append(message)

            print("[KAYNAK HATASI]", message)

            # Bir kaynak hata verdiğinde diğer kaynaklara devam edilir.
            continue

    try:
        save_topics(topics)

    except OSError as error:
        print("\n[HATA] Keşif dosyası kaydedilemedi:", error)
        return 1

    print("\n" + "=" * 55)
    print("KEŞİF TAMAMLANDI")
    print("=" * 55)

    print(f"Yeni bulunan aday: {newly_discovered}")
    print(f"Önceki aday sayısı: {initial_count}")
    print(f"Toplam kayıt: {len(topics)}")
    print(f"Taranan RSS kaynağı: {len(RSS_SOURCES)}")
    print(f"Hatalı kaynak sayısı: {len(source_errors)}")
    print(f"Rapor: {OUTPUT_FILE}")

    print("\nÖNEMLİ:")
    print("- RSS başlıkları doğrulanmış konu değildir.")
    print("- RSS bağlantısının açılması iddiayı kanıtlamaz.")
    print("- Bağımsız kaynak kontrolü ayrı yapılmalıdır.")
    print("- Keşfedilen aday sayısına üst sınır uygulanmaz.")

    return 0


if __name__ == "__main__":
    raise SystemExit(discover_topics())

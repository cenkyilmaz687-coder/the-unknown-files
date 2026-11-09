import feedparser
import json
from pathlib import Path
from datetime import datetime

BASE_DIR = Path(__file__).resolve().parent
DATA_DIR = BASE_DIR / "data"
DATA_DIR.mkdir(exist_ok=True)

OUTPUT_FILE = DATA_DIR / "discovered_topics.json"

RSS_SOURCES = [
    "https://www.sciencedaily.com/rss/strange_science.xml",
    "https://www.livescience.com/feeds/all",
    "https://phys.org/rss-feed/",
]

KEYWORDS = [
    "mystery", "mysterious", "discovery",
    "unexplained", "space", "ancient",
    "archaeology", "unknown"
]

def discover_topics():
    topics = []

    print("\nTHE UNKNOWN FILES - KONU KEŞİF SİSTEMİ")
    print("=" * 45)

    for source in RSS_SOURCES:
        print(f"\nKaynak taranıyor: {source}")

        try:
            feed = feedparser.parse(source)

            for entry in feed.entries[:30]:
                title = entry.get("title", "")
                summary = entry.get("summary", "")
                link = entry.get("link", "")

                text = (title + " " + summary).lower()

                if any(keyword in text for keyword in KEYWORDS):
                    topics.append({
                        "title": title,
                        "summary": summary[:500],
                        "source": source,
                        "link": link,
                        "discovered_at": datetime.now().isoformat()
                    })

        except Exception as error:
            print(f"Kaynak hatası: {error}")

    unique_topics = {
        topic["link"]: topic
        for topic in topics if topic["link"]
    }

    results = list(unique_topics.values())

    OUTPUT_FILE.write_text(
        json.dumps(results, ensure_ascii=False, indent=4),
        encoding="utf-8"
    )

    print(f"\nBulunan konu sayısı: {len(results)}")
    print(f"Rapor kaydedildi: {OUTPUT_FILE}")

if __name__ == "__main__":
    discover_topics()

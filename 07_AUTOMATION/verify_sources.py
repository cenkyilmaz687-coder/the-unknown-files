import json
from pathlib import Path
from urllib.request import Request, urlopen
from urllib.error import URLError, HTTPError
from datetime import datetime

BASE_DIR = Path(__file__).resolve().parent
INPUT_FILE = BASE_DIR / "data" / "discovered_topics.json"
OUTPUT_FILE = BASE_DIR / "data" / "verified_topics.json"

def check_link(url):
    if not url:
        return False

    try:
        request = Request(
            url,
            headers={"User-Agent": "Mozilla/5.0"}
        )

        with urlopen(request, timeout=15) as response:
            return 200 <= response.status < 400

    except (URLError, HTTPError, TimeoutError, ValueError):
        return False

def verify_sources():
    if not INPUT_FILE.exists():
        print("HATA: Keşif raporu bulunamadı.")
        return

    topics = json.loads(INPUT_FILE.read_text(encoding="utf-8"))
    verified = []

    print("\nTHE UNKNOWN FILES - KAYNAK KONTROLÜ")
    print("=" * 45)

    for topic in topics:
        link = topic.get("link", "")
        is_available = check_link(link)

        topic["link_status"] = (
            "accessible" if is_available else "unavailable"
        )
        topic["checked_at"] = datetime.now().isoformat()

        verified.append(topic)

        status = "ERİŞİLEBİLİR" if is_available else "ERİŞİLEMİYOR"
        print(f"{status} | {topic.get('title', 'Başlıksız')}")

    OUTPUT_FILE.write_text(
        json.dumps(verified, ensure_ascii=False, indent=4),
        encoding="utf-8"
    )

    accessible = sum(
        1 for topic in verified
        if topic["link_status"] == "accessible"
    )

    print("\nToplam konu:", len(verified))
    print("Erişilebilir bağlantı:", accessible)
    print("Rapor: verified_topics.json")

if __name__ == "__main__":
    verify_sources()

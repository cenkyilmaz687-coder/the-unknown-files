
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

    print("\nTHE UNKNOWN FILES - KAYNAK KONTROLÜ")
    print("=" * 50)

    for topic in topics:
        if not isinstance(topic, dict):
            continue

        link = topic.get("link", "").strip()
        title = topic.get("title", "").strip()

        normalized_link = link.lower().rstrip("/")
        normalized_title = title.lower().strip()

        if (
            normalized_link in seen_links
            or normalized_title in seen_titles
        ):
            print("MÜKERRER KONU:", title)
            continue

        seen_links.add(normalized_link)
        seen_titles.add(normalized_title)

        is_available = check_link(link)

        topic["link_status"] = (
            "accessible" if is_available else "unavailable"
        )

        topic["checked_at"] = datetime.now().isoformat()

        # Bağımsız kaynak doğrulaması henüz yapılmıyor.
        topic["independent_sources"] = []
        topic["independent_source_count"] = 0
        topic["source_verification_status"] = "not_verified"

        verified.append(topic)

        status = (
            "ERİŞİLEBİLİR"
            if is_available
            else "ERİŞİLEMİYOR"
        )

        print(f"{status} | {title}")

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

    print("\nTOPLAM KONU:", len(verified))
    print("MÜKERRER KAYITLAR ATLANDI:", len(topics) - len(verified))
    print("ERİŞİLEBİLİR:", accessible)
    print("BAĞIMSIZ KAYNAK DOĞRULAMASI: HENÜZ YAPILMADI")
    print("RAPOR: verified_topics.json")

    return 0


if __name__ == "__main__":
    raise SystemExit(verify_sources())

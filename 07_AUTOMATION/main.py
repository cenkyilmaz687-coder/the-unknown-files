
from pathlib import Path
from datetime import datetime
import json
import sys

PROJECT_NAME = "THE UNKNOWN FILES"
BASE_DIR = Path(__file__).resolve().parent
PROJECT_ROOT = BASE_DIR.parent


def check_project():
    print("=" * 50)
    print(f"{PROJECT_NAME} - AUTOMATION")
    print("=" * 50)
    print(f"Çalışma zamanı: {datetime.now():%Y-%m-%d %H:%M:%S}")
    print(f"Proje klasörü: {BASE_DIR}")

    folders = [
        "research",
        "scripts",
        "reports",
        "data",
    ]

    for folder in folders:
        path = BASE_DIR / folder
        path.mkdir(parents=True, exist_ok=True)
        print(f"[OK] {folder} klasörü hazır")

    config = {
        "project": PROJECT_NAME,
        "languages": ["tr", "en"],
        "content_format": "youtube_shorts",
        "auto_publish": False,
        "approval_required": True,
        "topic_selection": {
            "folder": "topic_selection",
            "unlimited_discovery": True,
            "minimum_independent_reliable_sources": 1,
            "minimum_weighted_score": 3.5,
            "shortlist_maximum": 10,
            "final_selection": 3,
            "shorts_scoring_separate": True,
        },
    }

    config_path = BASE_DIR / "config.json"
    config_path.write_text(
        json.dumps(config, ensure_ascii=False, indent=4),
        encoding="utf-8",
    )

    topic_selection_dir = PROJECT_ROOT / "topic_selection"

    print("\n--- PROJE DOSYA KONTROLÜ ---")

    if topic_selection_dir.is_dir():
        print("[OK] topic_selection klasörü bulundu")

        required_files = [
            "topic_schema.py",
            "scoring_criteria.json",
            "import_verified_topics.py",
            "review_io.py",
            "build_review_report.py",
            "apply_review_decisions.py",
            "test_review_tools.py",
        ]

        for filename in required_files:
            file_path = topic_selection_dir / filename

            if file_path.is_file():
                print(f"[OK] {filename}")
            else:
                print(f"[EKSİK] {filename}")
    else:
        print("[EKSİK] topic_selection klasörü bulunamadı")

    print("\nProje ayarları kaydedildi.")
    print("Otomatik yayınlama: KAPALI")
    print("İnsan onayı: ZORUNLU")
    print("Konu keşfi: SINIRSIZ")
    print("En düşük puan: 3.5 / 5")
    print("En fazla kısa liste: 10")
    print("Nihai seçim: 3")
    print("\nSistem kontrolü tamamlandı.")


if __name__ == "__main__":
    check_project()

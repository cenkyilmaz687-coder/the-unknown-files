
from pathlib import Path
from datetime import datetime
import json

PROJECT_NAME = "THE UNKNOWN FILES"
BASE_DIR = Path(__file__).resolve().parent

def check_project():
    print("=" * 45)
    print(f"{PROJECT_NAME} - AUTOMATION")
    print("=" * 45)
    print(f"Çalışma zamanı: {datetime.now():%Y-%m-%d %H:%M:%S}")
    print(f"Proje klasörü: {BASE_DIR}")
    
    folders = [
        "research",
        "scripts",
        "reports",
        "data"
    ]

    for folder in folders:
        path = BASE_DIR / folder
        path.mkdir(parents=True, exist_ok=True)
        print(f"[OK] {folder} klasörü hazır")

    config = {
        "project": PROJECT_NAME,
        "language": ["tr", "en"],
        "content_format": "youtube_shorts",
        "auto_publish": False,
        "approval_required": True
    }

    config_path = BASE_DIR / "config.json"
    config_path.write_text(
        json.dumps(config, ensure_ascii=False, indent=4),
        encoding="utf-8"
    )

    print("\nProje ayarları kaydedildi.")
    print("Otomatik yayınlama: KAPALI")
    print("İnsan onayı: ZORUNLU")
    print("\nİlk sistem kontrolü tamamlandı.")

if __name__ == "__main__":
    check_project()
  

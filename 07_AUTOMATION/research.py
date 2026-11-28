
import json
import os
from pathlib import Path
from datetime import datetime

BASE_DIR = Path(__file__).resolve().parent
DATA_DIR = BASE_DIR / "data"
IDEAS_FILE = DATA_DIR / "research_ideas.json"

PROJECT_NAME = "THE UNKNOWN FILES"

STARTER_IDEAS = [
    {
        "title": "Dyatlov Geçidi Olayı",
        "category": "Unsolved Events",
        "language": "tr",
        "priority": 5,
        "status": "research_needed",
        "source_status": "unverified",
        "origin": "starter_idea",
    },
    {
        "title": "Mary Celeste Hayalet Gemisi",
        "category": "Historical Mysteries",
        "language": "tr",
        "priority": 5,
        "status": "research_needed",
        "source_status": "unverified",
        "origin": "starter_idea",
    },
    {
        "title": "Roanoke Kayıp Kolonisi",
        "category": "Historical Mysteries",
        "language": "tr",
        "priority": 4,
        "status": "research_needed",
        "source_status": "unverified",
        "origin": "starter_idea",
    },
    {
        "title": "Voynich El Yazması",
        "category": "Historical Mysteries",
        "language": "tr",
        "priority": 4,
        "status": "research_needed",
        "source_status": "unverified",
        "origin": "starter_idea",
    },
    {
        "title": "Uzaydan Gelen Gizemli Sinyaller",
        "category": "Science & Space",
        "language": "tr",
        "priority": 4,
        "status": "research_needed",
        "source_status": "unverified",
        "origin": "starter_idea",
    },
]


def ensure_data_directory():
    DATA_DIR.mkdir(parents=True, exist_ok=True)


def load_ideas():
    """
    Araştırma adaylarını yükler.
    Dosya yoksa başlangıç adaylarını döndürür.
    Mevcut adayları otomatik olarak silmez veya sınırlandırmaz.
    """
    ensure_data_directory()

    if not IDEAS_FILE.exists():
        return [idea.copy() for idea in STARTER_IDEAS]

    try:
        data = json.loads(IDEAS_FILE.read_text(encoding="utf-8"))
    except (json.JSONDecodeError, OSError) as exc:
        raise RuntimeError(
            f"Araştırma dosyası okunamadı: {exc}"
        ) from exc

    if not isinstance(data, list):
        raise ValueError(
            "research_ideas.json içeriği bir liste olmalıdır."
        )

    valid_ideas = []

    for index, idea in enumerate(data, start=1):
        if not isinstance(idea, dict):
            print(
                f"[UYARI] {index}. kayıt atlandı: "
                "Kayıt bir JSON nesnesi değil."
            )
            continue

        title = idea.get("title")

        if not isinstance(title, str) or not title.strip():
            print(
                f"[UYARI] {index}. kayıt atlandı: "
                "Konu başlığı eksik."
            )
            continue

        valid_ideas.append(idea)

    return valid_ideas


def save_ideas(ideas):
    """
    Adayları geçici dosyaya yazar ve güvenli şekilde değiştirir.
    """
    ensure_data_directory()

    temporary_file = IDEAS_FILE.with_suffix(".json.tmp")

    try:
        temporary_file.write_text(
            json.dumps(
                ideas,
                ensure_ascii=False,
                indent=4,
            ),
            encoding="utf-8",
        )

        os.replace(temporary_file, IDEAS_FILE)

    except OSError:
        if temporary_file.exists():
            temporary_file.unlink()
        raise


def get_priority(idea):
    """
    Öncelik alanı hatalıysa varsayılan değer kullanır.
    Bu değer editoryal kalite puanı değildir.
    """
    priority = idea.get("priority", 0)

    try:
        return int(priority)
    except (TypeError, ValueError):
        return 0


def show_ideas():
    ideas = load_ideas()

    # Önceliğe göre sıralama yapılır.
    # Aday sayısına herhangi bir üst sınır uygulanmaz.
    ideas.sort(
        key=get_priority,
        reverse=True,
    )

    print("\n" + "=" * 50)
    print(f"{PROJECT_NAME} - ARAŞTIRMA ADAYLARI")
    print("=" * 50)

    if not ideas:
        print("Henüz araştırma adayı bulunmuyor.")

    for number, idea in enumerate(ideas, start=1):
        title = idea.get("title", "Başlıksız")
        category = idea.get("category", "Kategori belirtilmemiş")
        priority = get_priority(idea)
        status = idea.get("status", "research_needed")
        source_status = idea.get("source_status", "unverified")

        print(
            f"\n{number}. {title}"
            f"\n   Kategori: {category}"
            f"\n   Öncelik: {priority}/5"
            f"\n   Durum: {status}"
            f"\n   Kaynak durumu: {source_status}"
        )

    save_ideas(ideas)

    print("\n" + "-" * 50)
    print(f"Toplam araştırma adayı: {len(ideas)}")
    print("Aday sayısı sınırı: YOK")
    print("Kaynak doğrulaması: AYRI AŞAMA")
    print("Öncelik puanı: Nihai kalite puanı değildir.")
    print(f"Rapor zamanı: {datetime.now():%Y-%m-%d %H:%M}")
    print(f"Dosya: {IDEAS_FILE}")


if __name__ == "__main__":
    try:
        show_ideas()
    except (RuntimeError, ValueError, OSError) as exc:
        print(f"\n[HATA] {exc}")
        raise SystemExit(1)

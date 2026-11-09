
import json
from pathlib import Path
from datetime import datetime

BASE_DIR = Path(__file__).resolve().parent
DATA_DIR = BASE_DIR / "data"
DATA_DIR.mkdir(exist_ok=True)

IDEAS_FILE = DATA_DIR / "research_ideas.json"

STARTER_IDEAS = [
    {
        "title": "Dyatlov Geçidi Olayı",
        "category": "Unsolved Events",
        "language": "tr",
        "priority": 5,
        "status": "research_needed"
    },
    {
        "title": "Mary Celeste Hayalet Gemisi",
        "category": "Historical Mysteries",
        "language": "tr",
        "priority": 5,
        "status": "research_needed"
    },
    {
        "title": "Roanoke Kayıp Kolonisi",
        "category": "Historical Mysteries",
        "language": "tr",
        "priority": 4,
        "status": "research_needed"
    },
    {
        "title": "Voynich El Yazması",
        "category": "Historical Mysteries",
        "language": "tr",
        "priority": 4,
        "status": "research_needed"
    },
    {
        "title": "Uzaydan Gelen Gizemli Sinyaller",
        "category": "Science & Space",
        "language": "tr",
        "priority": 4,
        "status": "research_needed"
    }
]

def load_ideas():
    if IDEAS_FILE.exists():
        return json.loads(IDEAS_FILE.read_text(encoding="utf-8"))
    return STARTER_IDEAS.copy()

def save_ideas(ideas):
    IDEAS_FILE.write_text(
        json.dumps(ideas, ensure_ascii=False, indent=4),
        encoding="utf-8"
    )

def show_ideas():
    ideas = load_ideas()
    ideas.sort(key=lambda item: item["priority"], reverse=True)

    print("\nTHE UNKNOWN FILES - ARAŞTIRMA ADAYLARI")
    print("=" * 45)

    for number, idea in enumerate(ideas, start=1):
        print(
            f"{number}. {idea['title']} "
            f"| {idea['category']} "
            f"| Öncelik: {idea['priority']}/5"
        )

    save_ideas(ideas)
    print(f"\nToplam aday: {len(ideas)}")
    print(f"Rapor zamanı: {datetime.now():%Y-%m-%d %H:%M}")

if __name__ == "__main__":
    show_ideas()

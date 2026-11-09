import json
from pathlib import Path
from datetime import datetime

BASE_DIR = Path(__file__).resolve().parent
DATA_DIR = BASE_DIR / "data"

INPUT_FILE = DATA_DIR / "verified_topics.json"
OUTPUT_FILE = DATA_DIR / "research_report.md"

def create_report():
    if not INPUT_FILE.exists():
        print("HATA: verified_topics.json bulunamadı.")
        return

    topics = json.loads(INPUT_FILE.read_text(encoding="utf-8"))

    lines = [
        "# THE UNKNOWN FILES - ARAŞTIRMA RAPORU",
        "",
        f"Rapor tarihi: {datetime.now():%Y-%m-%d %H:%M}",
        f"Toplam konu: {len(topics)}",
        "",
        "> Bu rapor otomatik keşif sonuçlarını listeler. "
        "Henüz tarihsel doğrulama veya bağımsız teyit yapılmamıştır.",
        "",
        "---",
        ""
    ]

    for number, topic in enumerate(topics, start=1):
        status = topic.get("link_status", "not_checked")
        status_text = (
            "Erişilebilir"
            if status == "accessible"
            else "Erişilemiyor"
        )

        lines.extend([
            f"## {number}. {topic.get('title', 'Başlıksız')}",
            "",
            f"**Bağlantı durumu:** {status_text}",
            "",
            f"**Kaynak:** {topic.get('source', 'Belirtilmemiş')}",
            "",
            f"**Haber bağlantısı:** {topic.get('link', '')}",
            "",
            "**Özet:**",
            "",
            topic.get("summary", "Özet bulunamadı."),
            "",
            "---",
            ""
        ])

    OUTPUT_FILE.write_text(
        "\n".join(lines),
        encoding="utf-8"
    )

    print("\nARAŞTIRMA RAPORU OLUŞTURULDU")
    print("=" * 45)
    print("Raporlanan konu:", len(topics))
    print("Dosya:", OUTPUT_FILE)

if __name__ == "__main__":
    create_report()

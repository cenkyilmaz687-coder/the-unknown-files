
import json
from pathlib import Path
from datetime import datetime


BASE_DIR = Path(__file__).resolve().parent
DATA_DIR = BASE_DIR / "data"

INPUT_FILE = DATA_DIR / "verified_topics.json"
OUTPUT_FILE = DATA_DIR / "research_report.md"


def load_topics():
    if not INPUT_FILE.exists():
        raise FileNotFoundError(
            f"Dosya bulunamadı: {INPUT_FILE}"
        )

    try:
        data = json.loads(
            INPUT_FILE.read_text(encoding="utf-8")
        )
    except json.JSONDecodeError as error:
        raise ValueError(
            f"JSON biçimi hatalı: {error}"
        ) from error

    # Hem liste hem {"topics": [...]} formatını destekle.
    if isinstance(data, dict):
        topics = data.get("topics")

    else:
        topics = data

    if not isinstance(topics, list):
        raise ValueError(
            "verified_topics.json bir liste veya "
            "{'topics': [...]} yapısında olmalıdır."
        )

    return [
        topic
        for topic in topics
        if isinstance(topic, dict)
    ]


def markdown_text(value):
    """Rapor içindeki boş veya hatalı metinleri düzenler."""
    if value is None:
        return "Belirtilmemiş"

    value = str(value).strip()

    return value if value else "Belirtilmemiş"


def link_status_text(status):
    labels = {
        "accessible": "Erişilebilir",
        "unavailable": "Erişilemiyor",
        "blocked": "Erişim engellendi",
        "unknown": "Belirsiz",
        "aggregator_redirect": "Haber toplayıcıya yönlendiriliyor",
        "not_checked": "Kontrol edilmedi",
    }

    return labels.get(
        status,
        "Kontrol edilmedi"
    )


def verification_status_text(status):
    labels = {
        "one_or_more_accessible_source_candidates":
            "Erişilebilir kaynak adayları bulundu",

        "candidates_found_manual_access_check_needed":
            "Kaynak adayları bulundu; erişim kontrolü gerekli",

        "no_independent_candidates_found":
            "Bağımsız kaynak adayı bulunamadı",

        "search_error":
            "Kaynak arama hatası",
    }

    return labels.get(
        status,
        "Belirtilmemiş"
    )


def source_candidate_section(topic):
    sources = topic.get("independent_sources", [])

    if not isinstance(sources, list) or not sources:
        return [
            "**Kaynak adayları:**",
            "",
            "Kaynak adayı bulunamadı.",
            "",
        ]

    lines = [
        "**Bulunan kaynak adayları:**",
        "",
    ]

    for index, source in enumerate(sources, start=1):
        if not isinstance(source, dict):
            continue

        title = markdown_text(
            source.get("title")
        )

        publisher = markdown_text(
            source.get("publisher")
            or source.get("domain")
        )

        url = markdown_text(
            source.get("url")
        )

        status = link_status_text(
            source.get("link_status")
        )

        provider = markdown_text(
            source.get("provider")
        )

        independence = markdown_text(
            source.get("independence_status")
        )

        lines.extend([
            f"{index}. **{title}**",
            f"   - Yayıncı: {publisher}",
            f"   - Arama sağlayıcısı: {provider}",
            f"   - Bağlantı durumu: {status}",
            f"   - Bağımsızlık: {independence}",
            f"   - Bağlantı: {url}",
            "",
        ])

    return lines


def create_report():
    try:
        topics = load_topics()

    except (FileNotFoundError, ValueError, OSError) as error:
        print(f"HATA: {error}")
        return 1

    lines = [
        "# THE UNKNOWN FILES - ARAŞTIRMA RAPORU",
        "",
        f"Rapor tarihi: {datetime.now():%Y-%m-%d %H:%M}",
        f"Toplam konu: {len(topics)}",
        "",
        "> ÖNEMLİ: Bu rapor otomatik konu keşfi ve kaynak arama "
        "sonuçlarını gösterir. Kaynak adaylarının bulunması veya "
        "bağlantılarının açılması, iddiaların doğrulandığı ya da "
        "yayıncıların birbirinden bağımsız olduğu anlamına gelmez. "
        "Güvenilirlik, sahiplik, sendikasyon ve temel iddia kontrolü "
        "editör tarafından yapılmalıdır.",
        "",
        "---",
        "",
    ]

    status_counts = {}

    for number, topic in enumerate(topics, start=1):
        title = markdown_text(
            topic.get("title")
        )

        original_status = link_status_text(
            topic.get("link_status")
        )

        verification_status = verification_status_text(
            topic.get("source_verification_status")
        )

        reliability_status = markdown_text(
            topic.get("source_reliability_status", "not_reviewed")
        )

        claim_status = markdown_text(
            topic.get("claim_verification_status", "not_reviewed")
        )

        source_count = topic.get(
            "independent_source_candidate_count",
            0,
        )

        accessible_count = topic.get(
            "accessible_source_candidate_count",
            0,
        )

        blocked_count = topic.get(
            "blocked_source_candidate_count",
            0,
        )

        state = topic.get(
            "source_verification_status",
            "unknown",
        )

        status_counts[state] = (
            status_counts.get(state, 0) + 1
        )

        original_source = topic.get(
            "original_source",
            {},
        )

        if not isinstance(original_source, dict):
            original_source = {}

        original_link = (
            original_source.get("url")
            or topic.get("link", "")
        )

        original_publisher = (
            original_source.get("domain")
            or topic.get("source", "Belirtilmemiş")
        )

        lines.extend([
            f"## {number}. {title}",
            "",
            f"**RSS / ilk kaynak:** {markdown_text(original_publisher)}",
            "",
            f"**İlk kaynak bağlantısı:** {markdown_text(original_link)}",
            "",
            f"**İlk bağlantı durumu:** {original_status}",
            "",
            f"**Kaynak arama sonucu:** {verification_status}",
            "",
            f"**Bulunan kaynak adayı:** {source_count}",
            "",
            f"**Erişilebilir aday:** {accessible_count}",
            "",
            f"**Engellenen veya belirsiz aday:** {blocked_count}",
            "",
            f"**Kaynak güvenilirliği:** {reliability_status}",
            "",
            f"**Temel iddia doğrulaması:** {claim_status}",
            "",
            "**Özet:**",
            "",
            markdown_text(
                topic.get("summary")
                or topic.get("description")
            ),
            "",
        ])

        lines.extend(
            source_candidate_section(topic)
        )

        search_error = topic.get("source_search_error")

        if search_error:
            lines.extend([
                "**Kaynak arama hata açıklaması:**",
                "",
                str(search_error),
                "",
            ])

        lines.extend([
            "---",
            "",
        ])

    lines.extend([
        "## Genel Durum",
        "",
        f"Toplam işlenen konu: {len(topics)}",
        "",
    ])

    for state, count in sorted(status_counts.items()):
        lines.append(
            f"- {verification_status_text(state)}: {count}"
        )

    lines.extend([
        "",
        "## Editör Kontrolü",
        "",
        "- [ ] Kaynakların yayıncı güvenilirliği incelendi.",
        "- [ ] Yayıncıların sahiplik ilişkileri kontrol edildi.",
        "- [ ] Aynı haberin kopya veya sendikasyon olup olmadığı incelendi.",
        "- [ ] Kaynakların temel iddiayı gerçekten desteklediği kontrol edildi.",
        "- [ ] Kanıtlanmamış iddialar ve belirsizlikler ayrıştırıldı.",
        "- [ ] İnsan editör kaynak onayı verdi.",
        "",
        "> Bu rapor otomatik olarak yayın onayı vermez. "
        "İnsan editör onayı olmadan konu doğrulanmış kabul edilmez.",
        "",
    ])

    try:
        OUTPUT_FILE.parent.mkdir(
            parents=True,
            exist_ok=True,
        )

        temporary_file = OUTPUT_FILE.with_suffix(
            ".md.tmp"
        )

        temporary_file.write_text(
            "\n".join(lines),
            encoding="utf-8",
        )

        temporary_file.replace(OUTPUT_FILE)

    except OSError as error:
        print(
            f"HATA: Rapor kaydedilemedi: {error}"
        )
        return 1

    print("\nARAŞTIRMA RAPORU OLUŞTURULDU")
    print("=" * 50)
    print("Raporlanan konu:", len(topics))
    print("Dosya:", OUTPUT_FILE)

    return 0


if __name__ == "__main__":
    raise SystemExit(create_report())


"""Builds the human-readable source review report and decision templates.

The report distinguishes link reachability from editorial approval.
It never treats an accessible URL or a model opinion as an editor approval.
"""
from __future__ import annotations

import argparse
import json
import sys
from datetime import date, datetime
from pathlib import Path

import review_io as rio
import topic_schema as ts


HERE = Path(__file__).resolve().parent
REPO = HERE.parent
DATA_DIR = HERE / "data"
RUNTIME_DIR = REPO / "07_AUTOMATION" / "data"
REPORT_DIR = RUNTIME_DIR / "review_reports"
DEFAULT_TOPICS = DATA_DIR / "topics.json"
DEFAULT_REVIEWS = REPORT_DIR / "source_review.json"
DEFAULT_EVALUATIONS = DATA_DIR / "evaluations"
DEFAULT_OUT = REPORT_DIR
CRITERIA_PATH = HERE / "scoring_criteria.json"


def _read_json(path: Path, default=None):
    if not path.exists():
        return default
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError):
        return default


def _review_map(reviews):
    result = {}
    for review in reviews or []:
        if not isinstance(review, dict):
            continue
        try:
            key = (review["topic_id"], ts.normalize_url(review["url"]))
            result[key] = review
        except (KeyError, TypeError, ValueError):
            continue
    return result


def _model_opinions(evaluations, topic, source):
    """Model assessments are displayed as opinions, never as approvals."""
    if not isinstance(evaluations, dict):
        return []

    lines = []
    for model_name, payload in evaluations.items():
        if not isinstance(payload, dict):
            continue

        entries = payload.get("evaluations")
        if not isinstance(entries, list):
            continue

        for entry in entries:
            if not isinstance(entry, dict) or entry.get("topic_id") != topic.id:
                continue

            assessments = entry.get("source_assessments")
            if not isinstance(assessments, list):
                continue

            for assessment in assessments:
                if not isinstance(assessment, dict):
                    continue

                same_url = (
                    ts.normalize_url(assessment.get("url", ""))
                    == ts.normalize_url(source.url)
                )
                if not same_url:
                    continue

                reliable = assessment.get("reliable")
                supports = assessment.get("supports_claim")
                if not isinstance(reliable, bool) or not isinstance(supports, bool):
                    continue

                model_label = str(model_name).strip().capitalize()
                reliable_text = "güvenilir ✔" if reliable else "güvenilir ✖"
                support_text = (
                    "iddiayı destekliyor ✔"
                    if supports
                    else "iddiayı destekliyor ✖"
                )
                lines.append(
                    f"  - Model görüşü (onay değildir): {model_label}: "
                    f"{reliable_text}, {support_text}"
                )

    return lines


def _minimum_sources(criteria):
    return criteria.min_independent_reliable_sources


def _link_label(status):
    labels = {
        "ok": "Açıldı (yalnızca erişim)",
        "failed": "Açılamadı",
        "unchecked": "Kontrol edilmedi",
    }
    return labels.get(status, str(status))


def _source_status_label(check):
    if check.status == ts.FINAL_CLEARED:
        return "✅ kaynak şartı sağlandı — konu kaynak incelemesini geçti"

    if check.status == ts.FINAL_VETO:
        return "⛔ veto — konu kaynak yetersizliği nedeniyle seçilemez"

    return "⏳ BEKLEMEDE — kaynak incelemesi tamamlanmalı"


def render_report(topics, criteria, reviews=(), evaluations=None, today=""):
    """Return the complete Markdown source review report."""
    today = today or date.today().isoformat()
    review_by_key = _review_map(reviews)

    lines = [
        "# THE UNKNOWN FILES — Kaynak İnceleme Raporu",
        "",
        f"- Rapor tarihi: {today}",
        f"- Konu sayısı: {len(topics)}",
        f"- Rapor kodu: `{rio.package_hash(topics)}`",
        "",
        "## Önemli inceleme kuralı",
        "",
        "Bağlantının açılması yalnızca sayfaya erişimi gösterir; "
        "güvenilirlik veya iddia kanıtı değildir.",
        "Kaynağın güvenilirliğini veya iddiayı doğruladığını **göstermez**.",
        "Bağlantının açılması editör onayı anlamına gelmez ve tek başına "
        "konuyu seçilebilir yapmaz.",
        "",
        "Bir kaynağın onaylanabilmesi için yayıncının güvenilirliği, "
        "kaynağın bağımsızlığı ve içerikteki bilginin ilgili iddiayı "
        "doğrudan desteklemesi editör tarafından kontrol edilmelidir.",
        "Aynı yayıncının farklı sayfaları veya aynı haberin yeniden "
        "yayınları bağımsız kaynak olarak sayılamaz.",
        "RSS başlığı veya arama sonucu tek başına iddia doğrulaması değildir.",
        "En az 1 güvenilir, bağımsız ve iddiayı doğrudan destekleyen "
        "kaynağın editör tarafından onaylanması kaynak şartını karşılar.",
        "Model görüşleri editör onayının yerine geçmez.",
        "",
        "---",
        "",
    ]

    for topic_index, topic in enumerate(topics, 1):
        topic_sources = list(topic.sources)

        lines.extend([
            f"## {topic_index}. {topic.title}",
            "",
            topic.summary or "Özet bulunmuyor.",
            "",
        ])

        if not topic_sources:
            lines.extend([
                "⛔ veto — konu için kaynağı yok; konu seçilemez.",
                "",
                "---",
                "",
            ])
            continue

        check = ts.final_source_check(
            topic,
            list(reviews or []),
            criteria,
        )

        lines.append(_source_status_label(check))
        lines.append(
            f"- Editör onaylı bağımsız kaynak: "
            f"{check.approved_independent}/{_minimum_sources(criteria)}"
        )

        if check.veto_reasons:
            lines.extend([
                "- Kaynak inceleme notları:",
                *[f"  - {reason}" for reason in check.veto_reasons],
            ])

        lines.append("")

        for source_index, source in enumerate(topic_sources, 1):
            code = f"T{topic_index:02d}.{source_index}"
            key = (topic.id, ts.normalize_url(source.url))
            review = review_by_key.get(key)

            source_type_labels = {
                "rss_discovery": "RSS keşif kaydı — kanıt değildir",
                "independent_candidate": "Bağımsız kaynak adayı — editör incelemesi gerekli",
                "unclassified": "SINIFLANDIRILMAMIŞ — kanıt olarak sayılamaz",
            }
            source_type = getattr(source, "source_type", "unclassified")
            source_type_label = source_type_labels.get(
                source_type,
                "SINIFLANDIRILMAMIŞ — kanıt olarak sayılamaz",
            )

            lines.extend([
                f"### {code} · {source.publisher}",
                "",
                f"- Kaynak türü: {source_type_label}",
                f"- Adres: {source.url}",
                f"- Desteklediği iddia: {source.claim_supported}",
                f"- Bağlantı kontrolü: {_link_label(source.link_check)}",
            ])

            if source.link_check == "failed":
                lines.append(
                    "- Not: bağlantı açılana kadar onaylanamaz"
                )

            if review:
                status = review.get("status")

                if status == ts.STATUS_APPROVED:
                    lines.append(
                        f"- Editör kararı: ONAYLI — "
                        f"{review.get('reviewer', 'Bilinmiyor')}, "
                        f"{review.get('reviewed_at', 'Tarih yok')}"
                    )
                    if review.get("note"):
                        lines.append(f"- Editör notu: {review['note']}")

                elif status == ts.STATUS_REJECTED:
                    lines.append(
                        f"- Editör kararı: REDDEDİLDİ — "
                        f"{review.get('reviewer', 'Bilinmiyor')}, "
                        f"{review.get('reviewed_at', 'Tarih yok')}"
                    )
                    if review.get("note"):
                        lines.append(f"- Editör notu: {review['note']}")

                else:
                    lines.append("📝 Editör kararı: BEKLİYOR")
            else:
                lines.append("📝 Editör kararı: BEKLİYOR")

            lines.extend(_model_opinions(evaluations, topic, source))
            lines.append("")

        lines.extend(["---", ""])

    lines.extend([
        "## Karar ölçütü",
        "",
        "Bir konu, en az 1 güvenilir, bağımsız ve iddiayı doğrudan "
        "destekleyen kaynak editör tarafından onaylandığında kaynak "
        "incelemesini geçer.",
        "Kaynağın bağlantısının açılması tek başına onay için yeterli değildir.",
        "Editör onayından önce yayıncının güvenilirliği, kaynağın "
        "bağımsızlığı ve iddiayı destekleyen içerik kontrol edilmelidir.",
        "Aynı yayıncının birden fazla sayfası bağımsız kaynak sayılmaz.",
        "Editör notunda bu kontrollerin sonucu belirtilmelidir.",
        "Kaynak incelemesi bekleyen konular beklemede kalır.",
        "Kaynak şartını karşılamayan ve incelemesi tamamlanan konular veto edilir.",
        "Model görüşleri editör kararının yerine geçmez.",
        "",
    ])

    return "\n".join(lines)


def render_decisions_template(topics, reviews, report_hash, today=""):
    """Create a phone-friendly text file for manual editor decisions."""
    today = today or date.today().isoformat()
    review_by_key = _review_map(reviews)
    codes = rio.source_codes(topics)

    lines = [
        "# THE UNKNOWN FILES — Editör Kaynak Kararları",
        "# Her kaynak için: T01.1 onay | editör notu",
        "# Seçenekler: onay / ret / bekle",
        "# Onay veya ret kararında açıklayıcı editör notu zorunludur.",
        "# Kaynak onayı verirken:",
        "# 1. Yayıncının güvenilirliğini kontrol et.",
        "# 2. Kaynağın diğer kaynaklardan bağımsız olduğunu kontrol et.",
        "# 3. Kaynak içeriğinin videoda anlatılacak iddiayı doğrudan desteklediğini kontrol et.",
        "# 4. Bu kontrollerin sonucunu editör notuna yaz.",
        "# Sadece bağlantının açılması kaynak onayı için yeterli değildir.",
        "# RSS başlığı veya arama sonucu tek başına kanıt değildir.",
        "# Aynı yayıncının farklı sayfalarını iki bağımsız kaynak olarak sayma.",
        "",
        "editör: ",
        f"tarih: {today}",
        f"rapor: {report_hash}",
        "",
    ]

    for code, (topic_id, url) in codes.items():
        review = review_by_key.get((topic_id, url))

        if review and review.get("status") == ts.STATUS_APPROVED:
            status = "onay"
            note = review.get("note", "")
        elif review and review.get("status") == ts.STATUS_REJECTED:
            status = "ret"
            note = review.get("note", "")
        else:
            status = "bekle"
            note = ""

        lines.append(f"{code} {status} | {note}")

    return "\n".join(lines) + "\n"


def render_template_json(topics, report_hash):
    """Create a valid, all-pending source review document."""
    reviews = []

    for topic in topics:
        for source in topic.sources:
            reviews.append({
                "topic_id": topic.id,
                "url": ts.normalize_url(source.url),
                "status": ts.STATUS_PENDING,
                "reviewer": "",
                "reviewed_at": "",
                "note": "",
            })

    return {
        "schema_version": ts.SCHEMA_VERSION,
        "generated_at": datetime.now().isoformat(timespec="seconds"),
        "report_hash": report_hash,
        "reviews": reviews,
    }


def install_template(path, content, report_hash):
    """Create a missing template, keep an edited current one, or replace stale."""
    path = Path(path)

    if not path.exists():
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(content, encoding="utf-8")
        return "created"

    try:
        old_text = path.read_text(encoding="utf-8")
    except OSError:
        return "kept"

    old_hash = ""
    for line in old_text.splitlines():
        if line.strip().casefold().startswith("rapor:"):
            old_hash = line.split(":", 1)[1].strip()
            break

    if old_hash == report_hash:
        return "kept"

    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(content, encoding="utf-8")
    return "replaced"


def main(argv=None):
    parser = argparse.ArgumentParser(
        description="Kaynak inceleme raporu ve editör karar şablonları oluşturur."
    )
    parser.add_argument("--topics", default=str(DEFAULT_TOPICS))
    parser.add_argument("--reviews", default=str(DEFAULT_REVIEWS))
    parser.add_argument("--evaluations-dir", default=str(DEFAULT_EVALUATIONS))
    parser.add_argument("--criteria", default=str(CRITERIA_PATH))
    parser.add_argument("--out-dir", default=str(DEFAULT_OUT))
    parser.add_argument("--today", default=date.today().isoformat())
    args = parser.parse_args(argv)

    topics_path = Path(args.topics)
    reviews_path = Path(args.reviews)
    evaluations_dir = Path(args.evaluations_dir)
    out_dir = Path(args.out_dir)

    try:
        criteria = ts.load_criteria(Path(args.criteria))
        topics = ts.load_topics(topics_path, criteria)
    except (OSError, json.JSONDecodeError, ts.SchemaError) as exc:
        print(f"HATA: Konu paketi veya kriterler yüklenemedi: {exc}")
        return 1

    # Keşfedilen konu sayısı değişken olabilir.
    # Sabit expected_topic_count kontrolü özellikle uygulanmaz.

    reviews_doc = _read_json(reviews_path, default=None)

    if reviews_path.exists() and reviews_doc is None:
        print("HATA: Mevcut source_review.json okunamadı veya bozuk.")
        return 1

    reviews = []

    if reviews_doc is not None:
        if not isinstance(reviews_doc, dict):
            print("HATA: Mevcut source_review.json geçerli bir nesne değil.")
            return 1

        if reviews_doc.get("schema_version") != ts.SCHEMA_VERSION:
            print(
                "HATA: source_review.json schema_version geçersiz. "
                f"Beklenen: {ts.SCHEMA_VERSION}; "
                f"bulunan: {reviews_doc.get('schema_version')}."
            )
            return 1

        errors = ts.validate_source_reviews(
            reviews_doc,
            criteria,
            topics,
        )

        if errors:
            for error in errors:
                print("HATA:", error)
            print(
                "Geçersiz mevcut karar dosyası nedeniyle "
                "rapor oluşturulmadı."
            )
            return 1

        reviews = reviews_doc.get("reviews", [])

    evaluations = {}

    if evaluations_dir.exists():
        for path in sorted(evaluations_dir.glob("*.json")):
            data = _read_json(path)
            if isinstance(data, dict):
                evaluations[path.stem] = data

    report_hash = rio.package_hash(topics)

    report = render_report(
        topics,
        criteria,
        reviews,
        evaluations,
        args.today,
    )

    decisions = render_decisions_template(
        topics,
        reviews,
        report_hash,
        args.today,
    )

    template = render_template_json(topics, report_hash)

    template_errors = ts.validate_source_reviews(
        template,
        criteria,
        topics,
    )

    if template_errors:
        for error in template_errors:
            print("HATA:", error)
        return 1

    out_dir.mkdir(parents=True, exist_ok=True)

    (out_dir / "source_review_report.md").write_text(
        report,
        encoding="utf-8",
    )

    decision_path = out_dir / "review_decisions.txt"
    state = install_template(
        decision_path,
        decisions,
        report_hash,
    )

    print(f"Karar şablonu: {state} — {decision_path}")

    (out_dir / "source_review_template.json").write_text(
        json.dumps(template, ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8",
    )

    print(f"Rapor oluşturuldu: {out_dir / 'source_review_report.md'}")
    print(
        "JSON şablonu oluşturuldu: "
        f"{out_dir / 'source_review_template.json'}"
    )
    print(f"Rapor kodu: {report_hash}")

    return 0


if __name__ == "__main__":
    sys.exit(main())


"""Applies the editor's manual source decisions to source_review.json.

Link reachability and editorial approval are kept separate:
- A failed or unchecked link cannot be approved.
- An accessible link is not automatically approved.
- Every approval/rejection needs an editor and a meaningful note.
- Decisions must belong to the current topic package.
"""
from __future__ import annotations

import argparse
import json
import os
import sys
from dataclasses import dataclass, field
from datetime import date, datetime
from pathlib import Path

import review_io as rio
import topic_schema as ts


HERE = Path(__file__).resolve().parent
REPO = HERE.parent
RUNTIME_DIR = REPO / "07_AUTOMATION" / "data"
REPORT_DIR = RUNTIME_DIR / "review_reports"

DEFAULT_TOPICS = HERE / "data" / "topics.json"
DEFAULT_DECISIONS = HERE / "data" / "review_decisions.txt"
DEFAULT_REVIEWS = REPORT_DIR / "source_review.json"
CRITERIA_PATH = HERE / "scoring_criteria.json"

MIN_EDITOR_NOTE_LENGTH = 10


@dataclass
class ApplyResult:
    doc: dict | None = None
    errors: list[str] = field(default_factory=list)
    warnings: list[str] = field(default_factory=list)
    changes: list[str] = field(default_factory=list)
    checks: list = field(default_factory=list)


def _read_json(path: Path):
    try:
        return json.loads(path.read_text(encoding="utf-8")), None
    except (OSError, json.JSONDecodeError) as exc:
        return None, f"{path} okunamadı: {exc}"


def _source_for_code(topics, code: str):
    """Return the Topic and Source represented by a T01.2-style code."""
    if not isinstance(code, str) or not code.startswith("T"):
        return None, None

    try:
        topic_no, source_no = code[1:].split(".", 1)
        ti = int(topic_no) - 1
        si = int(source_no) - 1

        if ti < 0 or si < 0:
            return None, None

        topic = topics[ti]
        source = topic.sources[si]
        return topic, source

    except (ValueError, IndexError, TypeError):
        return None, None


def apply_decisions(
    topics: list,
    criteria,
    existing: dict | None,
    decision_text: str,
    today: str | None = None,
) -> ApplyResult:
    """Validate and apply a decision text; never writes files."""
    result = ApplyResult()
    today = today or date.today().isoformat()

    codes = rio.source_codes(topics)
    parsed = rio.parse_decisions(decision_text, set(codes))

    if parsed.errors:
        result.errors.extend(parsed.errors)
        return result

    current_hash = rio.package_hash(topics)

    if not parsed.report_hash:
        result.errors.append(
            "'rapor:' satırı yok; kararların hangi konu raporuna "
            "ait olduğu doğrulanamadı."
        )
        return result

    if parsed.report_hash != current_hash:
        result.errors.append(
            "Karar dosyası eski bir rapora ait. "
            f"Dosyadaki hash: {parsed.report_hash}; "
            f"güncel hash: {current_hash}."
        )
        return result

    editor = parsed.editor.strip()
    reviewed_on = parsed.reviewed_on.strip() or today

    # Validate every new decision before changing existing records.
    for decision in parsed.decisions:
        if decision.status == ts.STATUS_PENDING:
            continue

        if len(decision.note.strip()) < MIN_EDITOR_NOTE_LENGTH:
            result.errors.append(
                f"Satır {decision.line}: {decision.code} için "
                f"en az {MIN_EDITOR_NOTE_LENGTH} karakterlik "
                "açıklayıcı editör notu zorunludur."
            )
            continue

        _, source = _source_for_code(topics, decision.code)

        if source is None:
            result.errors.append(
                f"Satır {decision.line}: {decision.code} kaynak "
                "bilgisi bulunamadı."
            )
            continue

        if (
            decision.status == ts.STATUS_APPROVED
            and source.source_type != "independent_candidate"
        ):
            result.errors.append(
                f"Satır {decision.line}: {decision.code} onaylanamaz; "
                f"kaynak türü '{source.source_type}' bağımsız kanıt değildir."
            )
            continue

        if (
            decision.status == ts.STATUS_APPROVED
            and source.link_check != "ok"
        ):
            result.errors.append(
                f"Satır {decision.line}: {decision.code} onaylanamaz; "
                "bağlantı kontrolü 'ok' değil."
            )

    if result.errors:
        return result

    existing_reviews = []

    if existing is not None:
        if not isinstance(existing, dict):
            result.errors.append(
                "Mevcut source_review.json geçerli bir nesne değil."
            )
            return result

        # Older review files may contain only a "reviews" field.
        # Accept a missing version for backward compatibility,
        # but reject an explicitly unsupported version.
        existing_version = existing.get("schema_version")
        if (
            existing_version is not None
            and existing_version != ts.SCHEMA_VERSION
        ):
            result.errors.append(
                "Mevcut source_review.json schema_version geçersiz."
            )
            return result

        raw_reviews = existing.get("reviews", [])

        if not isinstance(raw_reviews, list):
            result.errors.append(
                "Mevcut source_review.json içindeki reviews "
                "alanı liste olmalıdır."
            )
            return result

        # Remove obsolete decisions that no longer belong to this package.
        kept_reviews, orphan_reviews = rio.split_orphans(
            raw_reviews,
            codes,
        )

        if orphan_reviews:
            result.warnings.append(
                f"{len(orphan_reviews)} eski kaynak kararı güncel "
                "konu paketinde bulunmadığı için atıldı."
            )

        cleaned_existing = dict(existing)
        cleaned_existing["reviews"] = kept_reviews

        validation_errors = ts.validate_source_reviews(
            cleaned_existing,
            criteria,
            topics,
        )

        if validation_errors:
            result.errors.extend(
                [
                    f"Mevcut source_review.json: {error}"
                    for error in validation_errors
                ]
            )
            return result

        existing_reviews = kept_reviews

    merged, changes, needs_editor = rio.merge_reviews(
        existing_reviews,
        parsed.decisions,
        codes,
        editor,
        reviewed_on,
    )

    if needs_editor:
        result.errors.append(
            "Bu kararları kaydetmek için editör adı gerekli: "
            + ", ".join(needs_editor)
        )
        return result

    result.changes = changes

    doc = {
        "schema_version": ts.SCHEMA_VERSION,
        "generated_at": datetime.now().isoformat(timespec="seconds"),
        "report_hash": current_hash,
        "reviews": merged,
    }

    validation_errors = ts.validate_source_reviews(
        doc,
        criteria,
        topics,
    )

    if validation_errors:
        result.errors.extend(validation_errors)
        return result

    result.checks = [
        ts.final_source_check(topic, merged, criteria)
        for topic in topics
    ]

    result.doc = doc
    return result


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description=(
            "Editör kararlarını source_review.json dosyasına uygular."
        )
    )
    parser.add_argument("--topics", default=str(DEFAULT_TOPICS))
    parser.add_argument("--decisions", default=str(DEFAULT_DECISIONS))
    parser.add_argument("--reviews", default=str(DEFAULT_REVIEWS))
    parser.add_argument("--criteria", default=str(CRITERIA_PATH))
    parser.add_argument("--today", default=date.today().isoformat())
    parser.add_argument("--dry-run", action="store_true")
    args = parser.parse_args(argv)

    topics_path = Path(args.topics)
    decisions_path = Path(args.decisions)
    reviews_path = Path(args.reviews)
    criteria_path = Path(args.criteria)

    try:
        criteria = ts.load_criteria(criteria_path)
        topics = ts.load_topics(topics_path, criteria)

    except (ts.SchemaError, OSError, json.JSONDecodeError) as exc:
        print(
            "HATA: Konu paketi veya puanlama kriterleri yüklenemedi: "
            f"{exc}"
        )
        return 1

    try:
        decision_text = decisions_path.read_text(encoding="utf-8")
    except OSError as exc:
        print(f"HATA: Karar dosyası okunamadı: {exc}")
        return 1

    existing = None

    if reviews_path.exists():
        existing, error = _read_json(reviews_path)

        if error:
            print(f"HATA: {error}")
            return 1

    result = apply_decisions(
        topics,
        criteria,
        existing,
        decision_text,
        args.today,
    )

    for warning in result.warnings:
        print("UYARI:", warning)

    if result.errors:
        for error in result.errors:
            print("HATA:", error)

        print("Hata olduğu için source_review.json değiştirilmedi.")
        return 1

    for change in result.changes:
        print("DEĞİŞİKLİK:", change)

    cleared = sum(
        1 for check in result.checks if check.selectable
    )

    vetoed = sum(
        1 for check in result.checks
        if check.status == ts.FINAL_VETO
    )

    awaiting = sum(
        1 for check in result.checks
        if check.status == ts.FINAL_AWAITING
    )

    print(
        f"Konu özeti: {cleared} kaynak şartını geçti, "
        f"{awaiting} beklemede, {vetoed} veto."
    )

    if args.dry_run:
        print("DRY-RUN: Dosyaya yazılmadı.")
        return 0

    reviews_path.parent.mkdir(parents=True, exist_ok=True)

    # Keep the previous file as a backup before replacing it.
    if reviews_path.exists():
        backup_path = reviews_path.with_name(
            "source_review.bak.json"
        )

        try:
            backup_path.write_text(
                reviews_path.read_text(encoding="utf-8"),
                encoding="utf-8",
            )

        except OSError as exc:
            print(f"HATA: Yedek dosya oluşturulamadı: {exc}")
            return 1

    temp_path = reviews_path.with_suffix(".tmp")

    try:
        temp_path.write_text(
            json.dumps(
                result.doc,
                ensure_ascii=False,
                indent=2,
            ) + "\n",
            encoding="utf-8",
        )

        os.replace(temp_path, reviews_path)

    except OSError as exc:
        try:
            temp_path.unlink(missing_ok=True)
        except OSError:
            pass

        print(f"HATA: source_review.json yazılamadı: {exc}")
        return 1

    print(f"Tamamlandı: {reviews_path}")
    return 0


if __name__ == "__main__":
    sys.exit(main())

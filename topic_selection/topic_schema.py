
from __future__ import annotations

import json
import math
from dataclasses import dataclass
from pathlib import Path
from urllib.parse import urlsplit, urlunsplit


SCHEMA_VERSION = "1.0"
MIN_CLAIM_LENGTH = 10

FINAL_AWAITING = "awaiting"
FINAL_CLEARED = "cleared"
FINAL_VETO = "veto"

STATUS_APPROVED = "approved"
STATUS_PENDING = "pending"
STATUS_REJECTED = "rejected"

VALID_LINK_CHECKS = {"ok", "failed", "unchecked"}
VALID_SOURCE_TYPES = {"rss_discovery", "independent_candidate", "unclassified"}
VALID_REVIEW_STATUSES = {
    STATUS_PENDING,
    STATUS_APPROVED,
    STATUS_REJECTED,
}


class SchemaError(ValueError):
    """Raised when project data does not match its schema."""


@dataclass(frozen=True)
class Source:
    url: str
    publisher: str
    claim_supported: str
    link_check: str
    link_checked_at: str | None = None
    source_type: str = "unclassified"


@dataclass(frozen=True)
class Topic:
    id: str
    title: str
    summary: str
    sources: tuple[Source, ...]


@dataclass(frozen=True)
class Criteria:
    weights: dict[str, float]
    directions: dict[str, str]
    labels: dict[str, str]
    min_independent_reliable_sources: int
    min_eligible_score: float
    disagreement_gap_threshold: int
    top_n: int
    expected_topic_count: int | None
    score_min: int
    score_max: int


@dataclass(frozen=True)
class TopicResult:
    weighted_score: float
    scores: dict[str, int]


@dataclass(frozen=True)
class SourceCheck:
    status: str
    selectable: bool
    approved_independent: int
    veto_reasons: tuple[str, ...]


def _read_json(path) -> dict:
    try:
        data = json.loads(Path(path).read_text(encoding="utf-8"))
    except OSError as exc:
        raise SchemaError(f"Dosya okunamadı: {path}: {exc}") from exc
    except json.JSONDecodeError as exc:
        raise SchemaError(f"Geçersiz JSON: {path}: {exc}") from exc

    if not isinstance(data, dict):
        raise SchemaError(f"JSON kök değeri nesne olmalı: {path}")

    return data


def _required_text(value, field: str) -> str:
    if not isinstance(value, str) or not value.strip():
        raise SchemaError(f"{field}: boş olmayan metin gerekli")
    return value.strip()


def normalize_url(value: str) -> str:
    if not isinstance(value, str):
        return ""

    try:
        parts = urlsplit(value.strip())
        scheme = parts.scheme.lower()
        host = (parts.hostname or "").lower()

        if scheme not in {"http", "https"} or not host:
            return ""

        if parts.username or parts.password:
            return ""

        port = parts.port
        if port and not (
            (scheme == "http" and port == 80)
            or (scheme == "https" and port == 443)
        ):
            host = f"{host}:{port}"

        path = parts.path.rstrip("/") or "/"

        return urlunsplit((scheme, host, path, parts.query, ""))

    except (ValueError, TypeError):
        return ""


def _positive_int(value, field: str) -> int:
    if not isinstance(value, int) or isinstance(value, bool) or value < 1:
        raise SchemaError(f"{field} pozitif tam sayı olmalı")
    return value


def load_criteria(path) -> Criteria:
    doc = _read_json(path)

    if doc.get("schema_version") != SCHEMA_VERSION:
        raise SchemaError("Desteklenmeyen criteria schema_version")

    score_scale = doc.get("score_scale")
    raw_criteria = doc.get("criteria")
    source_rules = doc.get("source_rules")
    selection = doc.get("selection")

    if not isinstance(score_scale, dict):
        raise SchemaError("score_scale alanı eksik")
    if not isinstance(raw_criteria, dict) or not raw_criteria:
        raise SchemaError("criteria alanı eksik")
    if not isinstance(source_rules, dict):
        raise SchemaError("source_rules alanı eksik")
    if not isinstance(selection, dict):
        raise SchemaError("selection alanı eksik")

    score_min = score_scale.get("min")
    score_max = score_scale.get("max")

    if (
        not isinstance(score_min, int)
        or isinstance(score_min, bool)
        or not isinstance(score_max, int)
        or isinstance(score_max, bool)
        or score_min >= score_max
    ):
        raise SchemaError("Puan aralığı geçersiz")

    weights = {}
    directions = {}
    labels = {}

    for key, item in raw_criteria.items():
        if not isinstance(item, dict):
            raise SchemaError(f"{key}: kriter nesnesi geçersiz")

        weight = item.get("weight")
        direction = item.get("direction")

        if (
            not isinstance(weight, (int, float))
            or isinstance(weight, bool)
            or not math.isfinite(weight)
            or weight < 0
        ):
            raise SchemaError(f"{key}: weight geçersiz")

        if direction not in {"higher_is_better", "lower_is_better"}:
            raise SchemaError(f"{key}: direction geçersiz")

        weights[key] = float(weight)
        directions[key] = direction
        labels[key] = str(item.get("label_tr", key))

    if abs(sum(weights.values()) - 1.0) > 0.0001:
        raise SchemaError("Kriter ağırlıklarının toplamı 1.0 olmalı")

    min_sources = _positive_int(
        source_rules.get("min_reliable_sources", source_rules.get("min_independent_reliable_sources")),
        "min_reliable_sources",
    )

    if min_sources != 2:
        raise SchemaError(
            "Bu projede en az 2 bağımsız güvenilir kaynak zorunludur"
        )

    min_score = selection.get("min_eligible_weighted_score")
    if (
        not isinstance(min_score, (int, float))
        or isinstance(min_score, bool)
        or not math.isfinite(min_score)
        or not score_min <= min_score <= score_max
    ):
        raise SchemaError("Minimum uygunluk puanı geçersiz")

    disagreement = selection.get("disagreement_gap_threshold", 2)
    if (
        not isinstance(disagreement, int)
        or isinstance(disagreement, bool)
        or disagreement < 0
    ):
        raise SchemaError("disagreement_gap_threshold geçersiz")

    top_n = _positive_int(doc.get("top_n", 3), "top_n")

    # Keşfedilen konu sayısı sınırsızdır.
    # expected_topic_count yalnızca eski JSON dosyalarıyla uyumluluk için okunur.
    expected_count = doc.get("expected_topic_count")
    if expected_count is not None:
        _positive_int(expected_count, "expected_topic_count")

    return Criteria(
        weights=weights,
        directions=directions,
        labels=labels,
        min_independent_reliable_sources=min_sources,
        min_eligible_score=float(min_score),
        disagreement_gap_threshold=disagreement,
        top_n=top_n,
        expected_topic_count=None,
        score_min=score_min,
        score_max=score_max,
    )


def load_topics(path, criteria: Criteria) -> list[Topic]:
    doc = _read_json(path)

    if doc.get("schema_version") != SCHEMA_VERSION:
        raise SchemaError("Desteklenmeyen topics schema_version")

    raw_topics = doc.get("topics")

    if not isinstance(raw_topics, list):
        raise SchemaError("topics alanı liste olmalı")

    topics = []
    seen_ids = set()

    for index, raw in enumerate(raw_topics, 1):
        if not isinstance(raw, dict):
            raise SchemaError(f"Konu {index}: nesne olmalı")

        topic_id = _required_text(raw.get("id"), f"Konu {index} id")
        title = _required_text(raw.get("title"), f"{topic_id} title")
        summary = raw.get("summary", "")

        if not isinstance(summary, str):
            raise SchemaError(f"{topic_id}: summary metin olmalı")

        if topic_id in seen_ids:
            raise SchemaError(f"Tekrarlanan konu ID: {topic_id}")
        seen_ids.add(topic_id)

        raw_sources = raw.get("sources", [])
        if not isinstance(raw_sources, list):
            raise SchemaError(f"{topic_id}: sources liste olmalı")

        sources = []
        seen_urls = set()

        for source_index, item in enumerate(raw_sources, 1):
            if not isinstance(item, dict):
                raise SchemaError(
                    f"{topic_id} kaynak {source_index}: nesne olmalı"
                )

            url = _required_text(
                item.get("url"),
                f"{topic_id} kaynak {source_index} url",
            )
            normalized = normalize_url(url)

            if not normalized:
                raise SchemaError(
                    f"{topic_id} kaynak {source_index}: geçersiz URL"
                )

            if normalized in seen_urls:
                raise SchemaError(
                    f"{topic_id}: tekrarlanan kaynak URL'si"
                )
            seen_urls.add(normalized)

            publisher = _required_text(
                item.get("publisher"),
                f"{topic_id} kaynak {source_index} publisher",
            )
            claim = _required_text(
                item.get("claim_supported"),
                f"{topic_id} kaynak {source_index} claim_supported",
            )

            if len(claim) < MIN_CLAIM_LENGTH:
                raise SchemaError(
                    f"{topic_id} kaynak {source_index}: "
                    "iddia açıklaması çok kısa"
                )

            link_check = item.get("link_check", "unchecked")
            if link_check not in VALID_LINK_CHECKS:
                raise SchemaError(
                    f"{topic_id} kaynak {source_index}: link_check geçersiz"
                )

            checked_at = item.get("link_checked_at")
            if checked_at is not None and not isinstance(checked_at, str):
                raise SchemaError(
                    f"{topic_id}: link_checked_at metin olmalı"
                )

            raw_source_type = item.get("source_type", "unclassified")
            source_type = (
                raw_source_type
                if isinstance(raw_source_type, str)
                and raw_source_type in VALID_SOURCE_TYPES
                else "unclassified"
            )

            sources.append(
                Source(
                    url=url,
                    publisher=publisher,
                    claim_supported=claim,
                    link_check=link_check,
                    link_checked_at=checked_at,
                    source_type=source_type,
                )
            )

        topics.append(
            Topic(
                id=topic_id,
                title=title,
                summary=summary,
                sources=tuple(sources),
            )
        )

    return topics


def compute_topic_result(
    evaluation: dict,
    topic: Topic,
    criteria: Criteria,
) -> TopicResult:
    if not isinstance(evaluation, dict):
        raise SchemaError("Değerlendirme nesnesi geçersiz")

    if evaluation.get("topic_id") != topic.id:
        raise SchemaError("Değerlendirme konu ID'si eşleşmiyor")

    raw_scores = evaluation.get("scores")
    if not isinstance(raw_scores, dict):
        raise SchemaError(f"{topic.id}: scores nesnesi gerekli")

    if set(raw_scores) != set(criteria.weights):
        raise SchemaError(
            f"{topic.id}: kriter puanları eksik veya fazla"
        )

    scores = {}
    total = 0.0

    for key, weight in criteria.weights.items():
        item = raw_scores[key]
        if not isinstance(item, dict):
            raise SchemaError(f"{topic.id}/{key}: puan nesnesi geçersiz")

        score = item.get("score")
        reason = item.get("reason")

        if (
            not isinstance(score, int)
            or isinstance(score, bool)
            or not criteria.score_min <= score <= criteria.score_max
        ):
            raise SchemaError(f"{topic.id}/{key}: puan geçersiz")

        if not isinstance(reason, str) or not reason.strip():
            raise SchemaError(f"{topic.id}/{key}: gerekçe gerekli")

        scores[key] = score
        effective_score = score

        if criteria.directions[key] == "lower_is_better":
            effective_score = (
                criteria.score_max + criteria.score_min - score
            )

        total += effective_score * weight

    return TopicResult(round(total, 3), scores)


def validate_evaluation(
    doc: dict,
    criteria: Criteria,
    topics: list[Topic],
) -> list[str]:
    errors = []

    if not isinstance(doc, dict):
        return ["Değerlendirme JSON nesnesi olmalı"]

    if doc.get("schema_version") != SCHEMA_VERSION:
        errors.append("schema_version geçersiz")

    if doc.get("evaluator") not in {"chatgpt", "claude"}:
        errors.append("evaluator chatgpt veya claude olmalı")

    evaluations = doc.get("evaluations")
    if not isinstance(evaluations, list):
        return errors + ["evaluations liste olmalı"]

    topic_map = {topic.id: topic for topic in topics}
    seen = set()

    for index, evaluation in enumerate(evaluations, 1):
        if not isinstance(evaluation, dict):
            errors.append(f"Değerlendirme {index}: nesne olmalı")
            continue

        topic_id = evaluation.get("topic_id")
        if topic_id not in topic_map:
            errors.append(f"Bilinmeyen topic_id: {topic_id!r}")
            continue

        if topic_id in seen:
            errors.append(f"Tekrarlanan değerlendirme: {topic_id}")
            continue

        seen.add(topic_id)

        try:
            compute_topic_result(
                evaluation,
                topic_map[topic_id],
                criteria,
            )
        except SchemaError as exc:
            errors.append(str(exc))

    missing = set(topic_map) - seen
    if missing:
        errors.append(
            "Eksik konu değerlendirmeleri: "
            + ", ".join(sorted(missing))
        )

    top3 = doc.get("top3")
    if not isinstance(top3, list):
        errors.append("top3 liste olmalı")
        return errors

    if len(top3) > criteria.top_n:
        errors.append(
            f"top3 en fazla {criteria.top_n} konu içermeli"
        )

    if any(not isinstance(item, str) for item in top3):
        errors.append("top3 konu ID'leri metin olmalı")
        return errors

    if len(set(top3)) != len(top3):
        errors.append("top3 içinde tekrar eden konu var")

    evaluation_map = {
        item["topic_id"]: item
        for item in evaluations
        if isinstance(item, dict)
        and isinstance(item.get("topic_id"), str)
    }

    eligible = []

    for topic_id, item in evaluation_map.items():
        if topic_id not in topic_map:
            continue

        try:
            result = compute_topic_result(
                item,
                topic_map[topic_id],
                criteria,
            )
        except SchemaError:
            continue

        if result.weighted_score >= criteria.min_eligible_score:
            eligible.append((topic_id, result.weighted_score))

    eligible.sort(key=lambda pair: (-pair[1], pair[0]))
    expected_top = [
        topic_id for topic_id, _ in eligible[:criteria.top_n]
    ]

    for topic_id in top3:
        if topic_id not in topic_map:
            errors.append(f"top3 bilinmeyen konu içeriyor: {topic_id}")
        elif topic_id not in evaluation_map:
            errors.append(f"top3 değerlendirilmemiş konu içeriyor: {topic_id}")

    if top3 != expected_top:
        errors.append(
            "top3, uygun konuların puan sıralamasıyla eşleşmiyor"
        )

    return errors


def validate_source_reviews(
    doc: dict,
    criteria: Criteria,
    topics: list[Topic],
) -> list[str]:
    if not isinstance(doc, dict):
        return ["Kaynak inceleme dosyası JSON nesnesi olmalı"]

    reviews = doc.get("reviews")
    if not isinstance(reviews, list):
        return ["reviews liste olmalı"]

    source_map = {
        (topic.id, normalize_url(source.url)): source
        for topic in topics
        for source in topic.sources
    }

    errors = []
    seen = set()

    for index, review in enumerate(reviews, 1):
        if not isinstance(review, dict):
            errors.append(f"İnceleme {index}: nesne olmalı")
            continue

        topic_id = review.get("topic_id")
        url = normalize_url(review.get("url", ""))
        status = review.get("status")
        key = (topic_id, url)

        if key not in source_map:
            errors.append(
                f"İnceleme {index}: bilinmeyen konu veya kaynak"
            )
            continue

        if key in seen:
            errors.append(
                f"İnceleme {index}: aynı kaynak için tekrar karar"
            )
            continue

        seen.add(key)

        if status not in VALID_REVIEW_STATUSES:
            errors.append(f"İnceleme {index}: status geçersiz")
            continue

        if status == STATUS_PENDING:
            continue

        for field in ("reviewer", "reviewed_at", "note"):
            value = review.get(field)
            if not isinstance(value, str) or not value.strip():
                errors.append(f"İnceleme {index}: {field} gerekli")

        source = source_map[key]
        if (
            status == STATUS_APPROVED
            and source.source_type != "independent_candidate"
        ):
            errors.append(
                f"İnceleme {index}: {source.source_type} türündeki kaynak "
                "bağımsız kanıt olarak onaylanamaz"
            )

        if status == STATUS_APPROVED and source.link_check != "ok":
            errors.append(
                f"İnceleme {index}: bağlantısı açılmayan kaynak onaylanamaz"
            )

    return errors


def final_source_check(
    topic: Topic,
    reviews: list[dict],
    criteria: Criteria,
) -> SourceCheck:
    source_map = {
        normalize_url(source.url): source
        for source in topic.sources
    }

    if not topic.sources:
        return SourceCheck(
            FINAL_VETO,
            False,
            0,
            ("Konu için kaynak bulunmuyor",),
        )

    review_map = {}

    for review in reviews:
        if not isinstance(review, dict):
            continue

        if review.get("topic_id") != topic.id:
            continue

        url = normalize_url(review.get("url", ""))
        if url in source_map:
            review_map[url] = review

    approved_publishers = set()
    rejected = []
    pending = []

    for url, source in source_map.items():
        if source.source_type != "independent_candidate":
            if source.source_type == "rss_discovery":
                rejected.append(
                    f"{source.publisher}: RSS keşif kaydı bağımsız kanıt sayılmaz"
                )
            else:
                rejected.append(
                    f"{source.publisher}: kaynak türü sınıflandırılmamış; "
                    "kanıt olarak sayılamaz"
                )
            continue

        review = review_map.get(url)

        if review is None:
            pending.append(f"{source.publisher}: inceleme bekliyor")
            continue

        status = review.get("status")

        if status == STATUS_REJECTED:
            rejected.append(
                f"{source.publisher}: editör tarafından reddedildi"
            )
            continue

        if status != STATUS_APPROVED:
            pending.append(f"{source.publisher}: onay bekliyor")
            continue

        if source.link_check != "ok":
            rejected.append(
                f"{source.publisher}: bağlantı doğrulanmadı"
            )
            continue

        note = review.get("note")
        if not isinstance(note, str) or len(note.strip()) < 10:
            rejected.append(
                f"{source.publisher}: doğrulama gerekçesi yetersiz"
            )
            continue

        approved_publishers.add(source.publisher.strip().casefold())

    approved_count = len(approved_publishers)
    required = criteria.min_independent_reliable_sources

    if approved_count >= required:
        return SourceCheck(
            FINAL_CLEARED,
            True,
            approved_count,
            (),
        )

    reasons = rejected + pending
    if pending:
        status = FINAL_AWAITING
    else:
        status = FINAL_VETO
        reasons.append("Güvenilir ve bağımsız kaynak doğrulaması başarısız")

    reasons.append(
        "Bağımsız editör onaylı kaynak sayısı yetersiz: "
        f"{approved_count}/{required}"
    )

    return SourceCheck(
        status,
        False,
        approved_count,
        tuple(reasons),
    )

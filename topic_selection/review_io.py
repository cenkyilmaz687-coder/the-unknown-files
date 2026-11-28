
"""Shared helpers for the editor review tools (stdlib only).

link_check : machine result, reachability only.
review     : human editorial decision (approved / rejected / pending).

A link check never creates or implies an editorial approval.
"""
from __future__ import annotations

import hashlib
import json
import re
from dataclasses import dataclass, field
from datetime import date

from topic_schema import (
    STATUS_APPROVED,
    STATUS_PENDING,
    STATUS_REJECTED,
    Topic,
    normalize_url,
)

STATUS_WORDS = {
    "onay": STATUS_APPROVED,
    "approved": STATUS_APPROVED,
    "a": STATUS_APPROVED,
    "ret": STATUS_REJECTED,
    "rejected": STATUS_REJECTED,
    "r": STATUS_REJECTED,
    "bekle": STATUS_PENDING,
    "pending": STATUS_PENDING,
    "b": STATUS_PENDING,
}

HEADER_KEYS = {
    "editör": "editor",
    "editor": "editor",
    "tarih": "reviewed_on",
    "rapor": "report_hash",
}

_LINE_RE = re.compile(
    r"^(T\d{2,}\.\d+)\s+([^\s|]+)\s*(?:\|(.*))?$",
    re.IGNORECASE,
)


# --------------------------------------------------------------- identity

def _source_type(source) -> str:
    """Return source type when available; support older schema objects."""
    value = getattr(source, "source_type", "")
    return value.strip() if isinstance(value, str) else ""


def package_hash(topics: list[Topic]) -> str:
    """Fingerprint all review-relevant package data.

    Includes source type so an RSS discovery record cannot silently be
    substituted for an independent source candidate without invalidating
    the previous review report.
    """
    canon = [
        {
            "id": topic.id,
            "title": topic.title,
            "summary": getattr(topic, "summary", ""),
            "sources": [
                {
                    "url": normalize_url(source.url),
                    "publisher": source.publisher,
                    "claim_supported": source.claim_supported,
                    "link_check": source.link_check,
                    "source_type": _source_type(source),
                }
                for source in topic.sources
            ],
        }
        for topic in topics
    ]

    blob = json.dumps(
        canon,
        ensure_ascii=False,
        sort_keys=True,
        separators=(",", ":"),
    )

    return hashlib.sha1(blob.encode("utf-8")).hexdigest()[:6]


def source_codes(topics: list[Topic]) -> dict[str, tuple[str, str]]:
    """T03.2 = third topic, second source -> (topic_id, normalized URL)."""
    codes: dict[str, tuple[str, str]] = {}

    for topic_index, topic in enumerate(topics, 1):
        for source_index, source in enumerate(topic.sources, 1):
            codes[f"T{topic_index:02d}.{source_index}"] = (
                topic.id,
                normalize_url(source.url),
            )

    return codes


# ----------------------------------------------------------- decision text

@dataclass(frozen=True)
class Decision:
    code: str
    status: str
    note: str
    line: int


@dataclass
class ParsedDecisions:
    editor: str = ""
    reviewed_on: str = ""
    report_hash: str = ""
    decisions: list[Decision] = field(default_factory=list)
    errors: list[str] = field(default_factory=list)


def _norm_key(key: str) -> str:
    # Turkish uppercase İ casefolds to i + combining dot.
    return key.strip().casefold().replace("\u0307", "")


def parse_decisions(
    text: str,
    valid_codes: set[str],
) -> ParsedDecisions:
    """Parse editor decisions; semantic rules are validated elsewhere."""
    out = ParsedDecisions()
    seen: dict[str, int] = {}

    normalized_codes = {code.upper() for code in valid_codes}

    for line_number, raw in enumerate(text.splitlines(), 1):
        line = raw.strip()

        if not line or line.startswith("#"):
            continue

        match = _LINE_RE.match(line)

        if match:
            code = match.group(1).upper()
            word = match.group(2).casefold()
            note = " ".join((match.group(3) or "").split())

            if code not in normalized_codes:
                out.errors.append(
                    f"Satır {line_number}: bilinmeyen kod {code}"
                )
                continue

            status = STATUS_WORDS.get(word)

            if status is None:
                out.errors.append(
                    f"Satır {line_number}: bilinmeyen karar "
                    f"'{match.group(2)}' (onay / ret / bekle)"
                )
                continue

            if code in seen:
                out.errors.append(
                    f"Satır {line_number}: {code} birden fazla kez "
                    f"yazılmış ({seen[code]}. satırda da var)"
                )
                continue

            seen[code] = line_number
            out.decisions.append(
                Decision(code, status, note, line_number)
            )
            continue

        key, separator, value = line.partition(":")
        header = HEADER_KEYS.get(_norm_key(key)) if separator else None

        if header:
            value = value.strip()

            if header == "reviewed_on" and value:
                try:
                    date.fromisoformat(value)
                except ValueError:
                    out.errors.append(
                        f"Satır {line_number}: tarih "
                        "YYYY-AA-GG biçiminde olmalı"
                    )
                    continue

            setattr(out, header, value)
            continue

        out.errors.append(
            f"Satır {line_number}: anlaşılamadı: {line[:40]!r}"
        )

    return out


# ------------------------------------------------------------------ merging

def _key(review: dict) -> tuple[str, str]:
    return (
        review["topic_id"],
        normalize_url(review["url"]),
    )


def split_orphans(
    existing: list[dict],
    codes: dict[str, tuple[str, str]],
) -> tuple[list[dict], list[dict]]:
    """Separate reviews whose topic/source pair no longer exists."""
    valid = set(codes.values())

    keep = [
        review
        for review in existing
        if _key(review) in valid
    ]

    orphans = [
        review
        for review in existing
        if _key(review) not in valid
    ]

    return keep, orphans


def merge_reviews(
    existing: list[dict],
    decisions: list[Decision],
    codes: dict[str, tuple[str, str]],
    editor: str,
    reviewed_on: str,
) -> tuple[list[dict], list[str], list[str]]:
    """Apply decisions while preserving unchanged reviewer/date data.

    Returns:
        merged reviews,
        change log,
        codes that require an editor name.

    'bekle' removes an existing decision; it does not create a pending
    review record.
    """
    by_key = {
        _key(review): review
        for review in existing
    }

    changes: list[str] = []
    needs_editor: list[str] = []

    for decision in decisions:
        if decision.code not in codes:
            # Defensive guard; parser should already reject this.
            continue

        key = codes[decision.code]
        old = by_key.get(key)

        if decision.status == STATUS_PENDING:
            if old is not None:
                del by_key[key]
                changes.append(
                    f"{decision.code}: inceleme sıfırlandı"
                )
            continue

        if (
            old is not None
            and old.get("status") == decision.status
            and (old.get("note") or "").strip() == decision.note
        ):
            continue

        if not editor.strip():
            needs_editor.append(decision.code)
            continue

        by_key[key] = {
            "topic_id": key[0],
            "url": key[1],
            "status": decision.status,
            "reviewer": editor.strip(),
            "reviewed_at": reviewed_on,
            "note": decision.note,
        }

        changes.append(
            f"{decision.code}: {decision.status}"
        )

    merged = [
        by_key[key]
        for key in sorted(by_key)
    ]

    return merged, changes, needs_editor


"""Shared helpers for the editor review tools (stdlib only).

Two things are kept strictly apart everywhere in this package:

  link_check : machine result, reachability only (verify_sources.py output).
  review     : human editorial decision (approved / rejected / pending).

Nothing here ever derives a review from a link_check.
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

# Short words so decisions are easy to type on a phone.
STATUS_WORDS = {
    "onay": STATUS_APPROVED, "approved": STATUS_APPROVED, "a": STATUS_APPROVED,
    "ret": STATUS_REJECTED, "rejected": STATUS_REJECTED, "r": STATUS_REJECTED,
    "bekle": STATUS_PENDING, "pending": STATUS_PENDING, "b": STATUS_PENDING,
}
HEADER_KEYS = {
    "editör": "editor", "editor": "editor",
    "tarih": "reviewed_on",
    "rapor": "report_hash",
}
_LINE_RE = re.compile(r"^(T\d{2,}\.\d+)\s+([^\s|]+)\s*(?:\|(.*))?$", re.IGNORECASE)


# --------------------------------------------------------------- identity
def package_hash(topics: list[Topic]) -> str:
    """Short fingerprint of everything a reviewer sees (ids, titles, sources,
    claims, link checks). Decisions made on an older package are rejected."""
    canon = [
        {
            "id": t.id,
            "title": t.title,
            "sources": [
                {
                    "url": normalize_url(s.url),
                    "publisher": s.publisher,
                    "claim_supported": s.claim_supported,
                    "link_check": s.link_check,
                }
                for s in t.sources
            ],
        }
        for t in topics
    ]
    blob = json.dumps(canon, ensure_ascii=False, sort_keys=True)
    return hashlib.sha1(blob.encode("utf-8")).hexdigest()[:6]


def source_codes(topics: list[Topic]) -> dict[str, tuple[str, str]]:
    """Phone-friendly codes: T03.2 = 3rd topic, 2nd source -> (topic_id, url)."""
    codes: dict[str, tuple[str, str]] = {}
    for ti, t in enumerate(topics, 1):
        for si, s in enumerate(t.sources, 1):
            codes[f"T{ti:02d}.{si}"] = (t.id, normalize_url(s.url))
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
    # "EDİTÖR".casefold() leaves a combining dot above; strip it.
    return key.strip().casefold().replace("\u0307", "")


def parse_decisions(text: str, valid_codes: set[str]) -> ParsedDecisions:
    """Parse the editor's plain-text decision file. Syntax only; semantic rules
    (notes, link state) are enforced later by topic_schema.validate_source_reviews."""
    out = ParsedDecisions()
    seen: dict[str, int] = {}
    for n, raw in enumerate(text.splitlines(), 1):
        line = raw.strip()
        if not line or line.startswith("#"):
            continue
        m = _LINE_RE.match(line)
        if m:
            code = m.group(1).upper()
            word = m.group(2).casefold()
            note = " ".join((m.group(3) or "").split())
            if code not in valid_codes:
                out.errors.append(f"Satır {n}: bilinmeyen kod {code}")
                continue
            status = STATUS_WORDS.get(word)
            if status is None:
                out.errors.append(
                    f"Satır {n}: bilinmeyen karar '{m.group(2)}' (onay / ret / bekle)"
                )
                continue
            if code in seen:
                out.errors.append(f"Satır {n}: {code} birden fazla kez yazılmış ({seen[code]}. satırda da var)")
                continue
            seen[code] = n
            out.decisions.append(Decision(code, status, note, n))
            continue
        key, sep, value = line.partition(":")
        header = HEADER_KEYS.get(_norm_key(key)) if sep else None
        if header:
            value = value.strip()
            if header == "reviewed_on" and value:
                try:
                    date.fromisoformat(value)
                except ValueError:
                    out.errors.append(f"Satır {n}: tarih YYYY-AA-GG biçiminde olmalı")
                    continue
            setattr(out, header, value)
            continue
        out.errors.append(f"Satır {n}: anlaşılamadı: {line[:40]!r}")
    return out


# ------------------------------------------------------------------ merging
def _key(review: dict) -> tuple[str, str]:
    return (review["topic_id"], normalize_url(review["url"]))


def split_orphans(
    existing: list[dict], codes: dict[str, tuple[str, str]]
) -> tuple[list[dict], list[dict]]:
    """Reviews whose (topic, url) is no longer in the current package."""
    valid = set(codes.values())
    keep = [r for r in existing if _key(r) in valid]
    orphans = [r for r in existing if _key(r) not in valid]
    return keep, orphans


def merge_reviews(
    existing: list[dict],
    decisions: list[Decision],
    codes: dict[str, tuple[str, str]],
    editor: str,
    reviewed_on: str,
) -> tuple[list[dict], list[str], list[str]]:
    """Apply decisions on top of existing reviews.

    Returns (merged reviews, change log, codes that need an editor name).
      - unchanged status+note keeps the original reviewer/date untouched
      - 'bekle' resets (removes) a review; it never writes a pending entry
    """
    by_key = {_key(r): r for r in existing}
    changes: list[str] = []
    needs_editor: list[str] = []
    for d in decisions:
        key = codes[d.code]
        old = by_key.get(key)
        if d.status == STATUS_PENDING:
            if old is not None:
                del by_key[key]
                changes.append(f"{d.code}: inceleme sıfırlandı")
            continue
        if old and old.get("status") == d.status and (old.get("note") or "").strip() == d.note:
            continue
        if not editor:
            needs_editor.append(d.code)
            continue
        by_key[key] = {
            "topic_id": key[0],
            "url": key[1],
            "status": d.status,
            "reviewer": editor,
            "reviewed_at": reviewed_on,
            "note": d.note,
        }
        changes.append(f"{d.code}: {d.status}")
    merged = [by_key[k] for k in sorted(by_key)]
    return merged, changes, needs_editor


"""Converts verify_sources.py output into the topic package (topics.json).

Input : data/verified_topics.json
Output: topic_selection/data/topics.json
"""
from __future__ import annotations

import argparse
import hashlib
import json
import os
import sys
from datetime import datetime
from pathlib import Path
from typing import Any, Callable
from urllib.parse import urlparse
from urllib.request import Request, urlopen

from review_io import package_hash
from topic_schema import (
    MIN_CLAIM_LENGTH,
    SCHEMA_VERSION,
    SchemaError,
    load_criteria,
    load_topics,
    normalize_url,
)

HERE = Path(__file__).resolve().parent
REPO = HERE.parent

LINK_STATUS_MAP = {"accessible": "ok", "unavailable": "failed"}
SUMMARY_KEYS = ("summary", "description", "snippet")
PUBLISHER_KEYS = ("source", "publisher", "source_name", "feed")


def _valid_url(value: Any) -> bool:
    return isinstance(value, str) and value.strip().startswith(("http://", "https://"))


def _first_str(item: dict, keys: tuple[str, ...]) -> str:
    for k in keys:
        v = item.get(k)
        if isinstance(v, str) and v.strip():
            return v.strip()
    return ""


def _host(url: str) -> str:
    host = urlparse(url).hostname or ""
    if host.startswith("www."):
        host = host[4:]
    return host or "bilinmeyen-yayıncı"


def topic_id_for(link: str, title: str) -> str:
    basis = normalize_url(link) if link else title.strip().casefold()
    return "t" + hashlib.sha1(basis.encode("utf-8")).hexdigest()[:6]


def probe_link(url: str, timeout: int = 15) -> bool:
    if not _valid_url(url):
        return False
    try:
        request = Request(url, headers={"User-Agent": "Mozilla/5.0"})
        with urlopen(request, timeout=timeout) as response:
            return 200 <= response.status < 400
    except (OSError, ValueError):
        return False


def convert_verified(items: list) -> tuple[list[dict], list[str]]:
    topics: list[dict] = []
    warnings: list[str] = []
    seen: set[str] = set()

    for i, item in enumerate(items, 1):
        if not isinstance(item, dict):
            warnings.append(f"Kayıt {i}: nesne değil, atlandı")
            continue

        title = _first_str(item, ("title",)) or "Başlıksız"
        raw_link = item.get("link")
        link = raw_link.strip() if isinstance(raw_link, str) else ""
        has_link = _valid_url(link)
        tid = topic_id_for(link if has_link else "", title)

        if tid in seen:
            warnings.append(f"Kayıt {i}: tekrar eden konu atlandı: {title[:50]}")
            continue
        seen.add(tid)

        sources: list[dict] = []

        if has_link:
            status = item.get("link_status")
            if status not in LINK_STATUS_MAP:
                warnings.append(
                    f"Kayıt {i}: link_status {status!r} tanınmadı, 'unchecked' sayıldı"
                )

            src = {
                "url": link,
                "publisher": _first_str(item, PUBLISHER_KEYS) or _host(link),
                "claim_supported": f"RSS başlığı: {title}",
                "link_check": LINK_STATUS_MAP.get(status, "unchecked"),
            }

            if isinstance(item.get("checked_at"), str):
                src["link_checked_at"] = item["checked_at"]

            sources.append(src)
        else:
            warnings.append(
                f"Kayıt {i}: geçerli link yok, kaynaksız konu eklendi: {title[:50]}"
            )

        topics.append({
            "id": tid,
            "title": title,
            "summary": _first_str(item, SUMMARY_KEYS),
            "sources": sources,
        })

    return topics, warnings


def parse_extra_sources(
    text: str, known_ids: set[str]
) -> tuple[list[tuple[str, dict]], list[str]]:
    """Lines: topic_id | Publisher | URL | supported claim"""
    extras: list[tuple[str, dict]] = []
    errors: list[str] = []
    ids = {k.casefold(): k for k in known_ids}

    for n, raw in enumerate(text.splitlines(), 1):
        line = raw.strip()
        if not line or line.startswith("#"):
            continue

        parts = [p.strip() for p in line.split("|", 3)]

        if len(parts) != 4:
            errors.append(
                f"Satır {n}: 4 alan gerekli (konu id | yayıncı | adres | iddia)"
            )
            continue

        tid, publisher, url, claim = parts

        if tid.casefold() not in ids:
            errors.append(f"Satır {n}: bilinmeyen konu id {tid!r}")
            continue

        if not publisher:
            errors.append(f"Satır {n}: yayıncı boş olamaz")
            continue

        if not _valid_url(url):
            errors.append(f"Satır {n}: geçersiz adres {url!r}")
            continue

        if len(claim) < MIN_CLAIM_LENGTH:
            errors.append(f"Satır {n}: desteklediği iddia yazılmalı")
            continue

        extras.append((
            ids[tid.casefold()],
            {
                "url": url,
                "publisher": publisher,
                "claim_supported": claim,
                "link_check": "unchecked",
            },
        ))

    return extras, errors


def merge_extras(
    topics: list[dict], extras: list[tuple[str, dict]]
) -> list[str]:
    errors: list[str] = []
    by_id = {t["id"]: t for t in topics}

    for tid, src in extras:
        topic = by_id[tid]
        existing = {normalize_url(s["url"]) for s in topic["sources"]}

        if normalize_url(src["url"]) in existing:
            errors.append(f"{tid}: bu adres zaten kaynak olarak var: {src['url']}")
            continue

        topic["sources"].append(src)

    return errors


def check_unchecked_links(
    topics: list[dict], prober: Callable[[str], bool], now: str
) -> int:
    count = 0

    for topic in topics:
        for source in topic["sources"]:
            if source["link_check"] == "unchecked":
                source["link_check"] = (
                    "ok" if prober(source["url"]) else "failed"
                )
                source["link_checked_at"] = now
                count += 1

    return count


def build_package(
    verified_items: list,
    extra_text: str = "",
    prober: Callable[[str], bool] | None = None,
    now: str | None = None,
) -> tuple[dict | None, list[str], list[str]]:
    now = now or datetime.now().isoformat(timespec="seconds")
    topics, warnings = convert_verified(verified_items)

    extras, errors = parse_extra_sources(
        extra_text, {t["id"] for t in topics}
    )
    errors += merge_extras(topics, extras)

    if errors:
        return None, warnings, errors

    if prober is not None:
        count = check_unchecked_links(topics, prober, now)
        warnings.append(
            f"{count} kaynağın bağlantısı kontrol edildi (yalnızca erişim)"
        )

    package = {
        "schema_version": SCHEMA_VERSION,
        "generated_at": now,
        "topics": topics,
    }

    return package, warnings, []


def main(
    argv: list[str] | None = None,
    prober: Callable[[str], bool] | None = None,
) -> int:
    ap = argparse.ArgumentParser(
        description="verified_topics.json -> topics.json"
    )
    ap.add_argument(
        "--input",
        default=str(REPO / "data" / "verified_topics.json"),
    )
    ap.add_argument(
        "--extras",
        default=str(HERE / "data" / "extra_sources.txt"),
    )
    ap.add_argument(
        "--output",
        default=str(HERE / "data" / "topics.json"),
    )
    ap.add_argument(
        "--check-links",
        action="store_true",
        help="Ek kaynakların bağlantısını kontrol et (yalnızca erişim)",
    )

    args = ap.parse_args(argv)

    try:
        raw = json.loads(
            Path(args.input).read_text(encoding="utf-8")
        )
    except (OSError, json.JSONDecodeError) as exc:
        print(f"HATA: {args.input} okunamadı: {exc}")
        return 1

    items = raw.get("topics") if isinstance(raw, dict) else raw

    if not isinstance(items, list):
        print("HATA: verified_topics.json bir konu listesi olmalı")
        return 1

    extras_path = Path(args.extras)
    extra_text = (
        extras_path.read_text(encoding="utf-8")
        if extras_path.exists()
        else ""
    )

    package, warnings, errors = build_package(
        items,
        extra_text,
        prober=(prober or probe_link) if args.check_links else None,
    )

    for warning in warnings:
        print("UYARI:", warning)

    if errors:
        for error in errors:
            print("HATA:", error)
        print("Hata olduğu için topics.json yazılmadı.")
        return 1

    output = Path(args.output)
    output.parent.mkdir(parents=True, exist_ok=True)

    tmp = output.with_suffix(".tmp")
    tmp.write_text(
        json.dumps(package, ensure_ascii=False, indent=2),
        encoding="utf-8",
    )
    os.replace(tmp, output)

    print(f"{len(package['topics'])} konu yazıldı: {output}")

    try:
        topics = load_topics(
            output,
            load_criteria(HERE / "scoring_criteria.json"),
        )
        print(
            f"Paket özeti: {package_hash(topics)} "
            "(eski raporlardaki 'rapor:' değeri geçersiz olabilir)"
        )
    except SchemaError as exc:
        print(f"UYARI: paket henüz incelemeye hazır değil: {exc}")

    return 0


if __name__ == "__main__":
    sys.exit(main())

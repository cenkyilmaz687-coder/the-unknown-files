
"""Converts verified source candidates into topics.json.

Input : 07_AUTOMATION/data/verified_topics.json
Output: topic_selection/data/topics.json
"""
from __future__ import annotations

import argparse
import hashlib
import json
import os
import sys
from datetime import datetime, timezone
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

LINK_STATUS_MAP = {
    "accessible": "ok",
    "unavailable": "failed",
    "blocked": "failed",
    "aggregator_redirect": "failed",
    "unknown": "unchecked",
    "not_checked": "unchecked",
}

SUMMARY_KEYS = ("summary", "description", "snippet")


def now_iso() -> str:
    return datetime.now(timezone.utc).replace(
        microsecond=0
    ).isoformat().replace("+00:00", "Z")


def _valid_url(value: Any) -> bool:
    return isinstance(value, str) and bool(normalize_url(value))


def _first_str(item: dict, keys: tuple[str, ...]) -> str:
    for key in keys:
        value = item.get(key)
        if isinstance(value, str) and value.strip():
            return value.strip()
    return ""


def _host(url: str) -> str:
    host = urlparse(url).hostname or ""
    return host[4:] if host.startswith("www.") else host


def topic_id_for(link: str, title: str) -> str:
    basis = normalize_url(link) if link else title.strip().casefold()
    return "t" + hashlib.sha1(
        basis.encode("utf-8")
    ).hexdigest()[:6]


def probe_link(url: str, timeout: int = 8) -> bool:
    if not _valid_url(url):
        return False

    try:
        request = Request(
            url,
            headers={"User-Agent": "Mozilla/5.0"},
        )
        with urlopen(request, timeout=timeout) as response:
            return 200 <= response.status < 400
    except Exception:
        return False


def convert_verified(items: list) -> tuple[list[dict], list[str]]:
    topics = []
    warnings = []
    seen_ids = set()

    for index, item in enumerate(items, 1):
        if not isinstance(item, dict):
            warnings.append(f"Kayıt {index}: nesne değil, atlandı")
            continue

        title = _first_str(item, ("title",)) or "Başlıksız"

        original_url = item.get("link", "")
        if not isinstance(original_url, str):
            original_url = ""

        topic_id = topic_id_for(original_url, title)

        if topic_id in seen_ids:
            warnings.append(
                f"Kayıt {index}: tekrar eden konu atlandı: {title[:50]}"
            )
            continue

        seen_ids.add(topic_id)

        sources = []
        seen_urls = set()

        # 1. Orijinal RSS kaynağını aktar.
        # RSS kaynağı bağımsız kaynak olarak değerlendirilmez.
        if _valid_url(original_url):
            original_url = original_url.strip()
            normalized = normalize_url(original_url)

            publisher = (
                _first_str(item, ("source",))
                or _host(original_url)
            )

            raw_status = item.get("link_status", "not_checked")

            if isinstance(raw_status, str):
                link_check = LINK_STATUS_MAP.get(
                    raw_status, "unchecked"
                )
            else:
                link_check = "unchecked"

            rss_source = {
                "url": original_url,
                "publisher": publisher,
                "claim_supported": f"RSS başlığı: {title}",
                "link_check": link_check,
            }

            checked_at = item.get("checked_at")
            if isinstance(checked_at, str) and checked_at.strip():
                rss_source["link_checked_at"] = checked_at

            sources.append(rss_source)
            seen_urls.add(normalized)

            if link_check == "unchecked":
                warnings.append(
                    f"{title[:50]}: RSS bağlantı durumu bilinmiyor"
                )

        # 2. Bağımsız kaynak adaylarını aktar.
        raw_sources = item.get("independent_sources", [])

        if not isinstance(raw_sources, list):
            raw_sources = []
            warnings.append(
                f"{title[:50]}: independent_sources liste değil"
            )

        for source_index, source in enumerate(raw_sources, 1):
            if not isinstance(source, dict):
                continue

            url = source.get("url", "")

            if not _valid_url(url):
                warnings.append(
                    f"{title[:40]}: {source_index}. kaynağın URL'si geçersiz"
                )
                continue

            url = url.strip()
            normalized = normalize_url(url)

            if normalized in seen_urls:
                continue

            seen_urls.add(normalized)

            publisher = _first_str(
                source, ("publisher", "domain")
            ) or _host(url)

            source_title = _first_str(source, ("title",))
            claim = _first_str(source, ("claim_supported",))

            # Kaynak başlığı iddianın doğrulandığı anlamına gelmez.
            # Editör incelemesi zorunludur.
            if len(claim) < MIN_CLAIM_LENGTH:
                claim = (
                    "Editör incelemesi bekliyor. "
                    f"Kaynak başlığı: {source_title or title}"
                )

            raw_status = source.get("link_status", "not_checked")

            if isinstance(raw_status, str):
                link_check = LINK_STATUS_MAP.get(
                    raw_status, "unchecked"
                )
            else:
                link_check = "unchecked"

            converted = {
                "url": url,
                "publisher": publisher,
                "claim_supported": claim,
                "link_check": link_check,
            }

            checked_at = source.get("checked_at")
            if isinstance(checked_at, str) and checked_at.strip():
                converted["link_checked_at"] = checked_at

            sources.append(converted)

            if link_check == "unchecked":
                warnings.append(
                    f"{title[:40]}: {publisher} kaynağının "
                    "bağlantı durumu bilinmiyor"
                )

        if not sources:
            warnings.append(
                f"{title[:50]}: kaynak adayı bulunamadı"
            )

        topics.append({
            "id": topic_id,
            "title": title,
            "summary": _first_str(item, SUMMARY_KEYS),
            "sources": sources,
        })

    return topics, warnings


def parse_extra_sources(
    text: str,
    known_ids: set[str],
) -> tuple[list[tuple[str, dict]], list[str]]:
    """Format: topic_id | Publisher | URL | supported claim"""
    extras = []
    errors = []
    ids = {value.casefold(): value for value in known_ids}

    for line_number, raw in enumerate(text.splitlines(), 1):
        line = raw.strip()

        if not line or line.startswith("#"):
            continue

        parts = [part.strip() for part in line.split("|", 3)]

        if len(parts) != 4:
            errors.append(
                f"Satır {line_number}: 4 alan gerekli "
                "(konu id | yayıncı | adres | iddia)"
            )
            continue

        topic_id, publisher, url, claim = parts

        if topic_id.casefold() not in ids:
            errors.append(
                f"Satır {line_number}: bilinmeyen konu id {topic_id!r}"
            )
            continue

        if not publisher:
            errors.append(
                f"Satır {line_number}: yayıncı boş olamaz"
            )
            continue

        if not _valid_url(url):
            errors.append(
                f"Satır {line_number}: geçersiz URL"
            )
            continue

        if len(claim) < MIN_CLAIM_LENGTH:
            errors.append(
                f"Satır {line_number}: desteklediği iddia açıklanmalı"
            )
            continue

        extras.append((
            ids[topic_id.casefold()],
            {
                "url": url,
                "publisher": publisher,
                "claim_supported": claim,
                "link_check": "unchecked",
            },
        ))

    return extras, errors


def merge_extras(
    topics: list[dict],
    extras: list[tuple[str, dict]],
) -> list[str]:
    errors = []
    by_id = {topic["id"]: topic for topic in topics}

    for topic_id, source in extras:
        topic = by_id[topic_id]

        existing = {
            normalize_url(item["url"])
            for item in topic["sources"]
        }

        if normalize_url(source["url"]) in existing:
            errors.append(
                f"{topic_id}: kaynak zaten mevcut: {source['url']}"
            )
            continue

        topic["sources"].append(source)

    return errors


def check_unchecked_links(
    topics: list[dict],
    prober: Callable[[str], bool],
    now: str,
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
    now = now or now_iso()

    topics, warnings = convert_verified(verified_items)

    extras, errors = parse_extra_sources(
        extra_text,
        {topic["id"] for topic in topics},
    )

    errors.extend(merge_extras(topics, extras))

    if errors:
        return None, warnings, errors

    if prober is not None:
        count = check_unchecked_links(topics, prober, now)
        warnings.append(
            f"{count} ek kaynağın bağlantısı kontrol edildi."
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
    parser = argparse.ArgumentParser(
        description="verified_topics.json -> topics.json"
    )

    parser.add_argument(
        "--input",
        default=str(
            REPO / "07_AUTOMATION" / "data" / "verified_topics.json"
        ),
    )

    parser.add_argument(
        "--extras",
        default=str(HERE / "data" / "extra_sources.txt"),
    )

    parser.add_argument(
        "--output",
        default=str(HERE / "data" / "topics.json"),
    )

    parser.add_argument(
        "--check-links",
        action="store_true",
        help="Unchecked bağlantıları ayrıca kontrol et",
    )

    args = parser.parse_args(argv)

    try:
        raw = json.loads(
            Path(args.input).read_text(encoding="utf-8")
        )
    except (OSError, json.JSONDecodeError) as exc:
        print(f"HATA: Girdi dosyası okunamadı: {exc}")
        return 1

    items = raw.get("topics") if isinstance(raw, dict) else raw

    if not isinstance(items, list):
        print(
            "HATA: verified_topics.json içinde "
            "topics listesi bulunamadı"
        )
        return 1

    extras_path = Path(args.extras)

    try:
        extra_text = (
            extras_path.read_text(encoding="utf-8")
            if extras_path.exists()
            else ""
        )
    except OSError as exc:
        print(f"HATA: Ek kaynak dosyası okunamadı: {exc}")
        return 1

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

        print("topics.json yazılmadı.")
        return 1

    output = Path(args.output)
    output.parent.mkdir(parents=True, exist_ok=True)

    temp = output.with_suffix(".tmp")

    temp.write_text(
        json.dumps(package, ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8",
    )

    os.replace(temp, output)

    print(f"\n{len(package['topics'])} konu aktarıldı: {output}")

    total_sources = sum(
        len(topic["sources"])
        for topic in package["topics"]
    )

    accessible_sources = sum(
        1
        for topic in package["topics"]
        for source in topic["sources"]
        if source["link_check"] == "ok"
    )

    print(f"Toplam kaynak adayı: {total_sources}")
    print(f"Erişilebilir kaynak: {accessible_sources}")

    try:
        criteria = load_criteria(
            HERE / "scoring_criteria.json"
        )

        loaded_topics = load_topics(output, criteria)

        print(
            f"Şema kontrolü başarılı. "
            f"Paket özeti: {package_hash(loaded_topics)}"
        )

    except SchemaError as exc:
        print(f"ŞEMA UYARISI: {exc}")

    return 0


if __name__ == "__main__":
    sys.exit(main())

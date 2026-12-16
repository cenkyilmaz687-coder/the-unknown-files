from __future__ import annotations

import argparse
import json
from datetime import date
from pathlib import Path
from urllib.parse import urlparse


REQUIRED = (
    "asset_id", "asset_type", "exact_local_path", "source_page_url",
    "direct_asset_url", "creator_or_rightsholder", "asset_title",
    "license_name_and_version", "license_evidence", "access_date",
    "commercial_use_allowed", "modification_allowed", "attribution_text",
    "restrictions", "authenticity_class", "review_status",
)
VALID_STATUSES = {"unverified", "cleared", "restricted", "rejected"}
PLACEHOLDERS = {"", "unknown", "pending", "tbd", "n/a", "na", "not provided", "not checked"}


def is_placeholder(value) -> bool:
    return not isinstance(value, str) or value.strip().casefold() in PLACEHOLDERS


def valid_http_url(value) -> bool:
    if not isinstance(value, str) or not value.strip():
        return False
    parsed = urlparse(value)
    return parsed.scheme == "https" and bool(parsed.netloc)


def audit_register(path: Path) -> list[str]:
    errors = []
    try:
        doc = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        return [f"{path}: cannot read JSON: {exc}"]
    if not isinstance(doc, dict) or not isinstance(doc.get("assets"), list):
        return [f"{path}: expected an object with an assets array"]
    if not isinstance(doc.get("topic_id"), str) or not doc["topic_id"].strip():
        errors.append(f"{path}: missing or invalid topic_id")
    if not doc["assets"]:
        errors.append(f"{path}: assets array is empty; no exact-file assets can be cleared")
    topic_root = path.parent.resolve()
    for index, asset in enumerate(doc["assets"], 1):
        prefix = f"{path} asset #{index}"
        if not isinstance(asset, dict):
            errors.append(f"{prefix}: entry must be an object")
            continue
        for field in REQUIRED:
            if field not in asset or asset[field] in (None, "", []):
                errors.append(f"{prefix}: missing {field}")
        status = asset.get("review_status")
        if status not in VALID_STATUSES:
            errors.append(f"{prefix}: invalid review_status {status!r}")
        for field in ("source_page_url", "direct_asset_url"):
            if not valid_http_url(asset.get(field)):
                errors.append(f"{prefix}: {field} must be an exact HTTPS URL")
        if status == "cleared":
            for field in ("creator_or_rightsholder", "asset_title", "license_name_and_version", "license_evidence", "access_date", "attribution_text", "restrictions"):
                if is_placeholder(asset.get(field)):
                    errors.append(f"{prefix}: cleared asset requires verified, non-placeholder {field}")
            access_date = asset.get("access_date")
            if isinstance(access_date, str) and not is_placeholder(access_date):
                try:
                    date.fromisoformat(access_date)
                except ValueError:
                    errors.append(f"{prefix}: access_date must use ISO format YYYY-MM-DD")
            for field in ("commercial_use_allowed", "modification_allowed"):
                if asset.get(field) is not True:
                    errors.append(f"{prefix}: cleared asset requires {field}=true")
            local = asset.get("exact_local_path")
            if isinstance(local, str) and local.strip():
                relative = Path(local)
                candidate = (topic_root / relative).resolve()
                if relative.is_absolute() or topic_root not in candidate.parents or not candidate.is_file():
                    errors.append(f"{prefix}: cleared asset file missing or outside topic folder")
            else:
                errors.append(f"{prefix}: cleared asset requires an exact local file path")
            if asset.get("authenticity_class") == "ai_generated" and not asset.get("ai_generated"):
                errors.append(f"{prefix}: AI-generated asset must be explicitly flagged")
    return errors


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description="Audit exact-file visual/audio rights registers")
    parser.add_argument("registers", nargs="+", type=Path)
    args = parser.parse_args(argv)
    errors = []
    for path in args.registers:
        errors.extend(audit_register(path))
    if errors:
        print("\n".join(f"FAIL: {error}" for error in errors))
        return 1
    print(f"Rights register structure passed: {len(args.registers)} file(s).")
    print("This validates record completeness only; it does not independently grant or verify a licence.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

from __future__ import annotations

import argparse
import json
from pathlib import Path


class SyncError(ValueError):
    pass


def sync(render_path: Path, voice_path: Path) -> None:
    try:
        render = json.loads(render_path.read_text(encoding="utf-8"))
        voice = json.loads(voice_path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        raise SyncError(f"Could not read manifests: {exc}") from exc
    outputs = voice.get("outputs")
    if not isinstance(outputs, dict):
        raise SyncError("Voiceover manifest has no outputs object")
    licenses = render.get("voice_licenses")
    if not isinstance(licenses, dict):
        raise SyncError("Render manifest has no voice_licenses object")
    for lang in ("tr", "en"):
        record = outputs.get(lang)
        if not isinstance(record, dict):
            raise SyncError(f"Voiceover manifest is missing {lang} output")
        required = ("provider", "model_license", "license_url", "attribution")
        if any(not isinstance(record.get(key), str) or not record[key].strip() for key in required):
            raise SyncError(f"{lang}: voiceover manifest is missing provider/license/URL/attribution")
        if record.get("commercial_use_allowed") is not True:
            raise SyncError(f"{lang}: commercial-use permission is not confirmed")
        licenses[lang] = {
            "provider": record["provider"],
            "license": record["model_license"],
            "license_url": record["license_url"],
            "commercial_use_allowed": True,
            "attribution": record["attribution"],
        }
    render_path.write_text(json.dumps(render, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description="Copy exact generated voice rights into the render manifest")
    parser.add_argument("--render-manifest", type=Path, required=True)
    parser.add_argument("--voice-manifest", type=Path, required=True)
    args = parser.parse_args(argv)
    try:
        sync(args.render_manifest, args.voice_manifest)
    except SyncError as exc:
        parser.exit(1, f"Voice license sync failed: {exc}\n")
    print(f"Updated voice rights in {args.render_manifest}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

from __future__ import annotations

import argparse
import json
import re
from pathlib import Path

ALLOWED_LICENSES = {"original", "public_domain", "cc0", "cc_by", "licensed_paid", "ai_generated"}


class ManifestBuildError(ValueError):
    pass


def safe_path(base: Path, value: str) -> Path | None:
    if not isinstance(value, str) or not value.strip():
        return None
    root = base.resolve()
    path = (base / value).resolve()
    return path if path != root and root in path.parents else None


def build(input_path: Path, output_path: Path) -> dict:
    base = input_path.parent
    try:
        doc = json.loads(input_path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        raise ManifestBuildError(f"Could not read scene asset register: {exc}") from exc
    if not isinstance(doc, dict):
        raise ManifestBuildError("Scene asset register must be a JSON object")
    topic_id = doc.get("topic_id")
    if not isinstance(topic_id, str) or not re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9._-]{0,63}", topic_id) or "REPLACE_WITH" in topic_id:
        raise ManifestBuildError("topic_id must be a safe folder name")

    source_register = doc.get("approved_sources_file", "approved_sources.md")
    source_path = safe_path(base, source_register)
    if source_path is None or not source_path.is_file():
        raise ManifestBuildError("Approved source register is missing or outside the topic folder")
    source_text = source_path.read_text(encoding="utf-8")
    if not re.search(r"https?://\S+", source_text) or "REPLACE_WITH" in source_text:
        raise ManifestBuildError("Approved source register must contain real source URLs, not placeholders")

    scenes = doc.get("scenes")
    if not isinstance(scenes, list) or not scenes:
        raise ManifestBuildError("scenes must be a non-empty list")
    result_scenes = []
    previous_end = 0.0
    for index, scene in enumerate(scenes, 1):
        if not isinstance(scene, dict):
            raise ManifestBuildError(f"Scene {index} must be an object")
        start, end = scene.get("start_sec"), scene.get("end_sec")
        if not isinstance(start, (int, float)) or isinstance(start, bool) or not isinstance(end, (int, float)) or isinstance(end, bool):
            raise ManifestBuildError(f"Scene {index} needs numeric start_sec and end_sec")
        if start != previous_end or end <= start or start < 0 or end > 60:
            raise ManifestBuildError(f"Scene {index} timeline must be continuous and within 0–60 seconds")
        image = scene.get("image")
        image_path = safe_path(base, image)
        if image_path is None or not image_path.is_file():
            raise ManifestBuildError(f"Scene {index} image is missing or outside the topic folder")
        for field in ("asset_source", "asset_creator", "asset_license_url", "asset_attribution"):
            value = scene.get(field)
            if not isinstance(value, str) or not value.strip() or "REPLACE_WITH" in value:
                raise ManifestBuildError(f"Scene {index} {field} is missing or a placeholder")
        if not scene["asset_source"].startswith(("https://", "http://", "original:", "ai_generated:")):
            raise ManifestBuildError(f"Scene {index} asset_source must be a real URL or explicit creation record")
        if not scene["asset_license_url"].startswith(("https://", "http://", "internal:")):
            raise ManifestBuildError(f"Scene {index} asset_license_url must be a real URL or internal rights record")
        if scene.get("asset_license") not in ALLOWED_LICENSES:
            raise ManifestBuildError(f"Scene {index} asset_license is not allowed")
        if scene.get("commercial_use_allowed") is not True:
            raise ManifestBuildError(f"Scene {index} commercial-use permission must be explicitly true")
        result_scenes.append({
            "image": image,
            "duration_sec": round(float(end - start), 3),
            "asset_source": scene["asset_source"],
            "asset_creator": scene["asset_creator"],
            "asset_license": scene["asset_license"],
            "asset_license_url": scene["asset_license_url"],
            "asset_attribution": scene["asset_attribution"],
            "commercial_use_allowed": True,
        })
        previous_end = float(end)
    if not 45 <= previous_end <= 60:
        raise ManifestBuildError("Complete scene timeline must be 45–60 seconds")

    manifest = {
        "topic_id": topic_id,
        "approved_sources_file": source_register,
        "scenes": result_scenes,
        "audio": {"tr": "audio/voiceover_tr.wav", "en": "audio/voiceover_en.wav"},
        "subtitles": {"tr": "captions/captions_tr.srt", "en": "captions/captions_en.srt"},
        "voice_licenses": {},
    }
    output_path.write_text(json.dumps(manifest, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    return manifest


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description="Build the FFmpeg render manifest from a checked scene asset rights register")
    parser.add_argument("--input", type=Path, required=True)
    parser.add_argument("--out", type=Path, default=Path("render_manifest.json"))
    args = parser.parse_args(argv)
    try:
        manifest = build(args.input, args.out)
    except ManifestBuildError as exc:
        parser.exit(1, f"Render manifest build blocked: {exc}\n")
    print(f"Render manifest created for {manifest['topic_id']} ({len(manifest['scenes'])} scenes)")
    print("Voice rights will be synced from voiceover_manifest.json after audio generation.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

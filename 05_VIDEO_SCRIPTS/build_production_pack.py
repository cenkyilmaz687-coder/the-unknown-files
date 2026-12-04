from __future__ import annotations

import argparse
import csv
import json
import re
from pathlib import Path

ALLOWED_LICENSES = {"original", "public_domain", "cc0", "cc_by", "licensed_paid", "ai_generated"}
LANGUAGES = {"tr": "Türkçe", "en": "English"}


class ProductionPackError(ValueError):
    """Raised when the automated source or bilingual production brief is invalid."""
    pass


def validate_brief(doc: dict) -> list[str]:
    errors: list[str] = []
    if not isinstance(doc, dict):
        return ["Production brief must be a JSON object"]

    for field in ("topic_id", "title", "category"):
        if not isinstance(doc.get(field), str) or not doc[field].strip():
            errors.append(f"{field} is required")
    topic_id = doc.get("topic_id")
    if isinstance(topic_id, str) and not re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9._-]{0,63}", topic_id):
        errors.append("topic_id must be a safe folder name (letters, numbers, dot, underscore or hyphen only)")

    if doc.get("source_review_status") not in {"ai_checked", "approved"}:
        errors.append("AI source verification must pass before production packaging")

    sources = doc.get("sources")
    if not isinstance(sources, list) or not sources:
        errors.append("At least one reliable source is required")
    else:
        if any(not isinstance(s, dict) for s in sources):
            errors.append("Every source record must be an object")
        qualifying = [
            s for s in sources
            if isinstance(s, dict)
            and s.get("status") in {"ai_checked", "approved"}
            and s.get("source_type") != "rss_discovery"
            and s.get("direct_claim_support") is True
            and isinstance(s.get("url"), str)
            and s["url"].startswith(("https://", "http://"))
            and isinstance(s.get("publisher"), str)
            and s["publisher"].strip()
        ]
        if not qualifying:
            errors.append("At least one reliable source directly supporting a key claim is required")

    # Topic approval is not a production gate; the owner selects after watching completed videos.

    scripts = doc.get("scripts")
    if not isinstance(scripts, dict):
        errors.append("scripts object is required")
    else:
        for lang in LANGUAGES:
            item = scripts.get(lang)
            if not isinstance(item, dict):
                errors.append(f"{lang} script object is required")
                continue
            for field in ("hook", "body", "closing"):
                if not isinstance(item.get(field), str) or not item[field].strip():
                    errors.append(f"{lang}.{field} is required")

    scenes = doc.get("scenes")
    if not isinstance(scenes, list) or not scenes:
        errors.append("At least one scene is required")
    else:
        previous_end = 0
        for i, scene in enumerate(scenes, 1):
            if not isinstance(scene, dict):
                errors.append(f"scene {i} must be an object")
                continue
            start, end = scene.get("start_sec"), scene.get("end_sec")
            if not isinstance(start, (int, float)) or not isinstance(end, (int, float)) or end <= start:
                errors.append(f"scene {i} has invalid time range")
                continue
            if start < 0 or end > 60:
                errors.append(f"scene {i} must fit within the 60-second Shorts limit")
            if start != previous_end:
                errors.append(f"scene {i} timeline must connect exactly to the previous scene")
            previous_end = end
            if not isinstance(scene.get("visual_description"), str) or not scene["visual_description"].strip():
                errors.append(f"scene {i} visual_description is required")
            if scene.get("asset_license") not in ALLOWED_LICENSES:
                errors.append(f"scene {i} asset_license is missing or not approved")
            if not isinstance(scene.get("asset_source"), str) or not scene["asset_source"].strip():
                errors.append(f"scene {i} asset_source is required")
        if scenes and isinstance(scenes[-1], dict):
            last_end = scenes[-1].get("end_sec")
            if isinstance(last_end, (int, float)) and not 45 <= last_end <= 60:
                errors.append("Shorts timeline must finish between 45 and 60 seconds")

    return errors


def render_script(doc: dict, lang: str) -> str:
    script = doc["scripts"][lang]
    title = script.get("title") or doc["title"]
    return "\n".join([
        f"# {title}", "",
        f"Topic ID: {doc['topic_id']}",
        f"Language: {LANGUAGES[lang]}",
        "Target: 45–60 seconds", "",
        "## Hook", script["hook"].strip(), "",
        "## Main narration", script["body"].strip(), "",
        "## Closing", script["closing"].strip(), "",
        "## Editorial reminder",
        "Verify every factual sentence against the recorded reliable source notes before recording.", "",
    ])


def build_pack(input_path: Path, output_dir: Path) -> Path:
    doc = json.loads(input_path.read_text(encoding="utf-8"))
    errors = validate_brief(doc)
    if errors:
        raise ProductionPackError("\n".join(errors))

    out = output_dir / doc["topic_id"]
    out.mkdir(parents=True, exist_ok=True)
    for lang in LANGUAGES:
        (out / f"script_{lang}.md").write_text(render_script(doc, lang), encoding="utf-8")
        script = doc["scripts"][lang]
        narration = " ".join(script[key].strip() for key in ("hook", "body", "closing"))
        (out / f"narration_{lang}.txt").write_text(narration + "\n", encoding="utf-8")

    voiceover_input = {
        "topic_id": doc["topic_id"],
        "voices": {
            "tr": {
                "engine": "freyatts",
                "model_id": "freyavoice/freya-tts",
                "device": "cpu",
                "text": " ".join(doc["scripts"]["tr"][key].strip() for key in ("hook", "body", "closing")),
                "provider": "FreyaTTS-small",
                "model_license": "Apache-2.0",
                "license_url": "https://github.com/freyavoiceai/FreyaTTS/blob/main/LICENSE",
                "attribution": "FreyaTTS-small by FreyaVoice; disclose synthetic narration where appropriate",
                "commercial_use_allowed": True,
            },
            "en": {
                "engine": "piper",
                "model": "models/en_US-ljspeech-high.onnx",
                "model_config": "models/en_US-ljspeech-high.onnx.json",
                "model_card": "models/MODEL_CARD",
                "text": " ".join(doc["scripts"]["en"][key].strip() for key in ("hook", "body", "closing")),
                "provider": "Piper en_US-ljspeech-high",
                "model_license": "Public Domain (LJ Speech dataset)",
                "license_url": "https://huggingface.co/rhasspy/piper-voices/blob/v1.0.0/en/en_US/ljspeech/high/MODEL_CARD",
                "attribution": "LJ Speech dataset; public-domain dataset",
                "commercial_use_allowed": True,
            },
        },
    }
    (out / "voiceover_input.json").write_text(
        json.dumps(voiceover_input, ensure_ascii=False, indent=2) + "\\n", encoding="utf-8"
    )

    scene_assets = {
        "topic_id": doc["topic_id"],
        "approved_sources_file": "approved_sources.md",
        "scenes": [],
    }
    for i, scene in enumerate(doc["scenes"], 1):
        scene_assets["scenes"].append({
            "image": f"assets/scene_{i:02d}.png",
            "start_sec": scene["start_sec"],
            "end_sec": scene["end_sec"],
            "visual_description": scene["visual_description"],
            "asset_source": "REPLACE_WITH_SOURCE_URL_OR_ai_generated:provider-model",
            "asset_creator": "REPLACE_WITH_ACTUAL_CREATOR_OR_GENERATOR",
            "asset_license": "ai_generated",
            "asset_license_url": "REPLACE_WITH_EXACT_LICENSE_URL_OR_INTERNAL_RIGHTS_RECORD",
            "asset_attribution": "REPLACE_WITH_REQUIRED_ATTRIBUTION_OR_NONE",
            "commercial_use_allowed": False,
        })
    (out / "scene_assets.json").write_text(
        json.dumps(scene_assets, ensure_ascii=False, indent=2) + "\\n", encoding="utf-8"
    )
    assets_dir = out / "assets"
    assets_dir.mkdir(exist_ok=True)
    (assets_dir / "README.md").write_text(
        "# Visual asset files\\n\\n"
        "Place the final licensed/generated scene images here using the exact filenames in scene_assets.json. "
        "Use vertical compositions suitable for 9:16 output.\\n\\n"
        "Before rendering, replace every REPLACE_WITH field in scene_assets.json with the actual source, creator, "
        "license URL or internal rights record, attribution, and confirmed commercial-use permission. "
        "Do not mark commercial use true unless the exact asset terms permit it.\\n\\n"
        "Never present generated illustrations as authentic archival or documentary evidence.\\n",
        encoding="utf-8",
    )

    with (out / "scene_plan.csv").open("w", encoding="utf-8-sig", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=["scene", "start_sec", "end_sec", "visual_description", "on_screen_text", "asset_source", "asset_license"])
        writer.writeheader()
        for i, scene in enumerate(doc["scenes"], 1):
            writer.writerow({"scene": i, **{k: scene.get(k, "") for k in writer.fieldnames if k != "scene"}})

    references = ["# Source register", ""]
    for i, source in enumerate(doc["sources"], 1):
        if source.get("status") in {"ai_checked", "approved"} and source.get("source_type") != "rss_discovery" and source.get("direct_claim_support") is True:
            references.extend([f"{i}. {source.get('publisher','Unknown publisher')}", f"   URL: {source['url']}", f"   Editor note: {source.get('verification_note', source.get('editor_note', 'Direct claim support checked'))}", ""])
    (out / "approved_sources.md").write_text("\n".join(references), encoding="utf-8")

    visual_prompts = ["# Visual generation prompts", "", "All images are illustrative unless the source is an authentic, licensed original. Never fabricate documentary evidence.", ""]
    for i, scene in enumerate(doc["scenes"], 1):
        visual_prompts.extend([
            f"## Scene {i} ({scene['start_sec']}–{scene['end_sec']}s)",
            scene["visual_description"].strip(),
            "Style: cinematic documentary, vertical 9:16 composition, realistic lighting, clear focal subject, no embedded text or logos.",
            "Avoid: fake archival photos, fabricated documents, false scientific imagery, watermarks, copied copyrighted characters or identifiable real-person likenesses without rights.",
            "",
        ])
    (out / "visual_prompts.md").write_text("\n".join(visual_prompts), encoding="utf-8")

    checklist = """# Production quality checklist

- [ ] Factual claims rechecked against approved sources
- [ ] Turkish script reviewed for natural narration
- [ ] English script culturally adapted, not mechanically translated
- [ ] Turkish voiceover recorded and pronunciation checked
- [ ] English voiceover recorded and pronunciation checked
- [ ] Captions created and synchronized separately for each language
- [ ] Every visual asset checked against its recorded license/source
- [ ] Visuals match the narration and do not imply fabricated evidence
- [ ] Audio levels, noise, pacing and transitions checked
- [ ] Final 45–60 second duration confirmed
- [ ] Owner's final approval recorded
- [ ] Manual upload completed by the owner

No automatic publishing is performed by this tool.
"""
    (out / "quality_checklist.md").write_text(checklist, encoding="utf-8")

    packet = {
        "topic_id": doc["topic_id"],
        "title": doc["title"],
        "category": doc["category"],
        "source_review_status": doc["source_review_status"],
        "owner_topic_approval": "not_required",
        "release_status": "production_quality_checks_pending_owner_video_selection_after_render",
        "languages": ["tr", "en"],
        "target_duration_seconds": [45, 60],
        "scene_count": len(doc["scenes"]),
        "files": ["script_tr.md", "script_en.md", "narration_tr.txt", "narration_en.txt", "voiceover_input.json", "scene_assets.json", "assets/README.md", "scene_plan.csv", "approved_sources.md", "visual_prompts.md", "quality_checklist.md"],
    }
    (out / "production_packet.json").write_text(json.dumps(packet, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    return out


def main(argv=None):
    parser = argparse.ArgumentParser(description="Build a bilingual Shorts production pack after two-model consensus")
    parser.add_argument("--input", type=Path, required=True)
    parser.add_argument("--out", type=Path, default=Path("production_output"))
    args = parser.parse_args(argv)
    try:
        out = build_pack(args.input, args.out)
    except (OSError, json.JSONDecodeError, ProductionPackError) as exc:
        parser.exit(1, f"Production pack blocked: {exc}\n")
    print(f"Production pack created: {out}")
    print("Production pack ready. Owner selection happens only after completed videos are delivered.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

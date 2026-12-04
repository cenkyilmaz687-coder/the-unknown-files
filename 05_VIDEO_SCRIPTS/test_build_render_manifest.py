import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
import build_render_manifest as builder


def source_register(tmp_path):
    (tmp_path / "approved_sources.md").write_text(
        "# Sources\nhttps://example.org/reliable-source\n", encoding="utf-8"
    )


def scene(image, start, end):
    return {
        "image": image, "start_sec": start, "end_sec": end,
        "asset_source": "original:THE UNKNOWN FILES",
        "asset_creator": "THE UNKNOWN FILES",
        "asset_license": "original",
        "asset_license_url": "internal:original-creation-record",
        "asset_attribution": "Original project visual",
        "commercial_use_allowed": True
    }


def test_builds_manifest_from_rights_register(tmp_path):
    source_register(tmp_path)
    (tmp_path / "scene_01.png").write_bytes(b"x")
    (tmp_path / "scene_02.png").write_bytes(b"x")
    data = {"topic_id": "T001", "scenes": [
        scene("scene_01.png", 0, 20), scene("scene_02.png", 20, 50)
    ]}
    input_path = tmp_path / "scene_assets.json"
    output_path = tmp_path / "render_manifest.json"
    input_path.write_text(json.dumps(data), encoding="utf-8")
    manifest = builder.build(input_path, output_path)
    assert manifest["scenes"][0]["duration_sec"] == 20
    assert manifest["scenes"][1]["duration_sec"] == 30
    assert manifest["audio"]["tr"] == "audio/voiceover_tr.wav"
    assert manifest["subtitles"] == {"tr": "captions/captions_en.srt"}
    assert manifest["voice_licenses"] == {}


def test_rejects_scene_path_traversal(tmp_path):
    source_register(tmp_path)
    input_path = tmp_path / "scene_assets.json"
    input_path.write_text(json.dumps({"topic_id": "T001", "scenes": [
        scene("../outside.png", 0, 50)
    ]}), encoding="utf-8")
    try:
        builder.build(input_path, tmp_path / "render_manifest.json")
    except builder.ManifestBuildError as exc:
        assert "missing or outside" in str(exc)
    else:
        raise AssertionError("Path traversal must be blocked")


def test_rejects_discontinuous_timeline(tmp_path):
    source_register(tmp_path)
    (tmp_path / "a.png").write_bytes(b"x")
    (tmp_path / "b.png").write_bytes(b"x")
    input_path = tmp_path / "scene_assets.json"
    input_path.write_text(json.dumps({"topic_id": "T001", "scenes": [
        scene("a.png", 0, 20), scene("b.png", 21, 50)
    ]}), encoding="utf-8")
    try:
        builder.build(input_path, tmp_path / "render_manifest.json")
    except builder.ManifestBuildError as exc:
        assert "continuous" in str(exc)
    else:
        raise AssertionError("Timeline gap must be blocked")


def test_rejects_unconfirmed_asset_commercial_use(tmp_path):
    source_register(tmp_path)
    (tmp_path / "a.png").write_bytes(b"x")
    data = {"topic_id": "T001", "scenes": [scene("a.png", 0, 50)]}
    data["scenes"][0]["commercial_use_allowed"] = False
    input_path = tmp_path / "scene_assets.json"
    input_path.write_text(json.dumps(data), encoding="utf-8")
    try:
        builder.build(input_path, tmp_path / "render_manifest.json")
    except builder.ManifestBuildError as exc:
        assert "commercial-use permission" in str(exc)
    else:
        raise AssertionError("Unconfirmed commercial use must be blocked")


def test_rejects_unreplaced_topic_id(tmp_path):
    source_register(tmp_path)
    (tmp_path / "a.png").write_bytes(b"x")
    input_path = tmp_path / "scene_assets.json"
    input_path.write_text(json.dumps({"topic_id": "REPLACE_WITH_TOPIC_ID", "scenes": [
        scene("a.png", 0, 50)
    ]}), encoding="utf-8")
    try:
        builder.build(input_path, tmp_path / "render_manifest.json")
    except builder.ManifestBuildError as exc:
        assert "safe folder name" in str(exc)
    else:
        raise AssertionError("Topic placeholder must be rejected")

import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
import build_production_pack as bp


def brief():
    return {
        "topic_id": "T001", "title": "The mystery", "category": "science",
        "source_review_status": "ai_checked", "owner_topic_approval": "not_required",
        "sources": [
            {"url": "https://example.org/source", "publisher": "Example", "status": "ai_checked", "source_type": "reliable_source", "direct_claim_support": True, "verification_note": "Directly supports the key factual claim"}
        ],
        "scripts": {
            "tr": {"hook": "Bu olay neden yaşandı?", "body": "Araştırmanın Türkçe anlatımı.", "closing": "Sizce neden?"},
            "en": {"hook": "Why did this happen?", "body": "The English narration of the research.", "closing": "What do you think?"}
        },
        "scenes": [
            {"start_sec": 0, "end_sec": 10, "visual_description": "Opening image", "asset_source": "Original artwork", "asset_license": "original"},
            {"start_sec": 10, "end_sec": 50, "visual_description": "Evidence sequence", "asset_source": "NASA public domain page", "asset_license": "public_domain"}
        ]
    }


def test_valid_brief_passes():
    assert bp.validate_brief(brief()) == []


def test_pending_ai_source_check_blocks_pack():
    d = brief(); d["source_review_status"] = "pending"
    assert any("AI source verification" in e for e in bp.validate_brief(d))


def test_one_reliable_source_is_enough():
    assert bp.validate_brief(brief()) == []


def test_rss_discovery_is_not_evidence():
    d = brief(); d["sources"][0]["source_type"] = "rss_discovery"
    assert any("At least one reliable source directly" in e for e in bp.validate_brief(d))


def test_missing_direct_claim_support_blocks_pack():
    d = brief(); [source.update({"direct_claim_support": False}) for source in d["sources"]]
    assert any("At least one reliable source directly" in e for e in bp.validate_brief(d))


def test_unknown_asset_license_blocks_pack():
    d = brief(); d["scenes"][0]["asset_license"] = "unknown"
    assert any("asset_license" in e for e in bp.validate_brief(d))


def test_scene_gap_blocks_pack():
    d = brief(); d["scenes"][1]["start_sec"] = 12
    assert any("timeline must connect" in e for e in bp.validate_brief(d))


def test_shorter_than_45_seconds_blocks_pack():
    d = brief(); d["scenes"][-1]["end_sec"] = 40
    assert any("finish between 45 and 60" in e for e in bp.validate_brief(d))


def test_bilingual_pack_and_owner_gate(tmp_path):
    path = tmp_path / "brief.json"; path.write_text(json.dumps(brief()), encoding="utf-8")
    out = bp.build_pack(path, tmp_path / "out")
    packet = json.loads((out / "production_packet.json").read_text(encoding="utf-8"))
    assert (out / "script_tr.md").exists() and (out / "script_en.md").exists()
    assert (out / "narration_tr.txt").exists() and (out / "narration_en.txt").exists()
    assert (out / "visual_prompts.md").exists()
    voice_input = json.loads((out / "voiceover_input.json").read_text(encoding="utf-8"))
    assert voice_input["voices"]["tr"]["text"] == "Bu olay neden yaşandı? Araştırmanın Türkçe anlatımı. Sizce neden?"
    assert voice_input["voices"]["en"]["engine"] == "piper"
    scene_assets = json.loads((out / "scene_assets.json").read_text(encoding="utf-8"))
    assert [scene["image"] for scene in scene_assets["scenes"]] == ["assets/scene_01.png", "assets/scene_02.png"]
    assert scene_assets["scenes"][0]["commercial_use_allowed"] is False
    assert (out / "assets" / "README.md").exists()
    assert "voiceover_input.json" in packet["files"]
    assert packet["release_status"] == "production_quality_checks_pending_owner_video_selection_after_render"
    assert packet["languages"] == ["tr", "en"]

def test_path_traversal_topic_id_rejected():
    d = brief(); d["topic_id"] = "../outside"
    assert any("safe folder name" in e for e in bp.validate_brief(d))


def test_rss_record_does_not_count_as_reliable_source_even_if_other_source_exists():
    d = brief()
    d["sources"].append({"url":"https://rss.example/item","publisher":"RSS","status":"approved",
                         "source_type":"rss_discovery","independent":True,"direct_claim_support":True,
                         "editor_note":"This must not be accepted as evidence"})
    assert bp.validate_brief(d) == []

def test_invalid_source_record_rejected_without_crashing():
    d = brief(); d["sources"].append(None)
    assert any("Every source record" in e for e in bp.validate_brief(d))

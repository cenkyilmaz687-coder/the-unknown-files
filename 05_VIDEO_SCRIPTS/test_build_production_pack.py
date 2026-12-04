import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
import build_production_pack as bp


def brief():
    return {
        "topic_id": "T001", "title": "The mystery", "category": "science",
        "source_review_status": "approved", "owner_topic_approval": False,
        "sources": [
            {"url": "https://example.org/source", "publisher": "Example", "status": "approved", "source_type": "independent_candidate", "independent": True, "direct_claim_support": True, "editor_note": "Editor checked direct support"},
            {"url": "https://science.example.net/report", "publisher": "Science Example", "status": "approved", "source_type": "independent_candidate", "independent": True, "direct_claim_support": True, "editor_note": "Independent editor verified claim"}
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


def test_unapproved_sources_block_pack():
    d = brief(); d["source_review_status"] = "pending"
    assert any("Human source review" in e for e in bp.validate_brief(d))


def test_rss_cannot_be_approved_as_independent_evidence():
    d = brief(); d["sources"][0]["source_type"] = "rss_discovery"
    assert any("No source satisfies" in e for e in bp.validate_brief(d))


def test_missing_direct_claim_support_blocks_pack():
    d = brief(); [source.update({"direct_claim_support": False}) for source in d["sources"]]
    assert any("No source satisfies" in e for e in bp.validate_brief(d))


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
    assert packet["release_status"] == "owner_approval_pending"
    assert packet["languages"] == ["tr", "en"]

def test_path_traversal_topic_id_rejected():
    d = brief(); d["topic_id"] = "../outside"
    assert any("safe folder name" in e for e in bp.validate_brief(d))


def test_approved_rss_record_rejected_even_if_other_source_exists():
    d = brief()
    d["sources"].append({"url":"https://rss.example/item","publisher":"RSS","status":"approved",
                         "source_type":"rss_discovery","independent":True,"direct_claim_support":True,
                         "editor_note":"This must not be accepted as evidence"})
    assert any("RSS discovery records cannot be approved" in e for e in bp.validate_brief(d))

def test_invalid_source_record_rejected_without_crashing():
    d = brief(); d["sources"].append(None)
    assert any("Every source record" in e for e in bp.validate_brief(d))

import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
import build_selected_production_packs as selected


def brief(topic_id="T001"):
    return {
        "topic_id": topic_id, "title": "The mystery", "category": "science",
        "source_review_status": "ai_checked", "owner_topic_approval": "not_required",
        "sources": [{"url": "https://example.org/source", "publisher": "Example",
                     "status": "ai_checked", "source_type": "reliable_source",
                     "direct_claim_support": True, "verification_note": "Supports a key claim"}],
        "scripts": {
            "tr": {"hook": "Bu olay neden yaşandı?", "body": "Türkçe anlatım.", "closing": "Sizce neden?"},
            "en": {"hook": "Why did this happen?", "body": "English narration.", "closing": "What do you think?"}
        },
        "scenes": [
            {"start_sec": 0, "end_sec": 10, "visual_description": "Opening", "asset_source": "Original", "asset_license": "original"},
            {"start_sec": 10, "end_sec": 50, "visual_description": "Evidence", "asset_source": "Public domain", "asset_license": "public_domain"}
        ]
    }


def test_builds_only_consensus_briefs(tmp_path):
    queue = tmp_path / "queue.json"
    queue.write_text(json.dumps({"topics": [{"topic_id": "T001"}]}), encoding="utf-8")
    briefs = tmp_path / "briefs"
    briefs.mkdir()
    (briefs / "T001.json").write_text(json.dumps(brief()), encoding="utf-8")
    outputs = selected.build_selected(queue, briefs, tmp_path / "out")
    assert len(outputs) == 1
    assert (outputs[0] / "script_tr.md").is_file()
    assert (outputs[0] / "script_en.md").is_file()


def test_rejects_brief_not_in_consensus_queue(tmp_path):
    queue = tmp_path / "queue.json"
    queue.write_text(json.dumps({"topics": [{"topic_id": "T001"}]}), encoding="utf-8")
    briefs = tmp_path / "briefs"
    briefs.mkdir()
    (briefs / "T002.json").write_text(json.dumps(brief("T002")), encoding="utf-8")
    try:
        selected.build_selected(queue, briefs, tmp_path / "out")
    except selected.QueueBuildError as exc:
        assert "not in the current two-model consensus queue" in str(exc)
    else:
        raise AssertionError("Non-consensus brief must be blocked")


def test_no_brief_is_a_safe_noop(tmp_path):
    queue = tmp_path / "queue.json"
    queue.write_text(json.dumps({"topics": [{"topic_id": "T001"}]}), encoding="utf-8")
    assert selected.build_selected(queue, tmp_path / "missing", tmp_path / "out") == []

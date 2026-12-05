import json
import sys
from pathlib import Path
import pytest

sys.path.insert(0, str(Path(__file__).parent))
import prepare_production_queue as pq

WEIGHTS = {
    "source_verifiability": 0.25,
    "curiosity_hook": 0.20,
    "shorts_fit": 0.15,
    "visual_potential": 0.15,
    "originality": 0.10,
    "bilingual_fit": 0.10,
    "risk": 0.05,
}

def fixture():
    criteria = {
        key: {"weight": weight, "direction": "lower_is_better" if key == "risk" else "higher_is_better"}
        for key, weight in WEIGHTS.items()
    }
    topics = [{
        "id": f"T{i}",
        "title": f"Mystery {i}",
        "summary": "A documented research topic.",
        "sources": [{"url": f"https://example.org/{i}", "source_type": "primary", "claim_supported": "Core claim"}],
    } for i in (1, 2, 3)]
    package = {
        "package_version": "1.0",
        "package_hash": "abc123",
        "topics": topics,
        "criteria": {
            "criteria": criteria,
            "selection": {"min_eligible_weighted_score": 3.5, "disagreement_gap_threshold": 2},
        },
    }
    def model(name):
        return {
            "model": name,
            "package_version": "1.0",
            "package_hash": "abc123",
            "rubric_status": "aligned",
            "preferred_top_three": ["T1", "T2", "T3"],
            "evaluations": [{
                "topic_id": f"T{i}",
                "scores": {key: {"score": 4, "reason": "Evidence reviewed."} for key in WEIGHTS},
                "source_veto": False,
                "independent_source_count": 1,
                "fact_status": "supported",
            } for i in (1, 2, 3)],
        }
    selection = {
        "schema_version": "1.0",
        "package_hash": "abc123",
        "decision_method": "explicit_joint_deliberation",
        "selection_status": "consensus_confirmed",
        "final_top_three_selected": True,
        "selected_topics": [{
            "topic_id": f"T{i}",
            "rationale": "Both models agreed after reviewing evidence and objections.",
            "objections_resolved": ["Source and framing concerns addressed."],
        } for i in (1, 2, 3)],
        "joint_discussion": {
            "summary": "Both models compared their independent rankings, reviewed evidence and risks, and explicitly agreed on these three topics.",
            "resolved_objections": ["No automatic list intersection was used."],
        },
        "confirmations": {"chatgpt": True, "claude": True},
    }
    return package, model("chatgpt"), model("claude"), selection

def test_builds_queue_only_for_explicit_joint_consensus(tmp_path):
    package, chatgpt, claude, selection = fixture()
    paths = [tmp_path / name for name in ("p.json", "a.json", "b.json", "s.json")]
    for path, data in zip(paths, (package, chatgpt, claude, selection)):
        path.write_text(json.dumps(data), encoding="utf-8")
    result = pq.build_files(*paths, tmp_path / "out")
    assert result["selected_count"] == 3
    for topic_id in ("T1", "T2", "T3"):
        folder = tmp_path / "out" / topic_id
        assert (folder / "RESEARCH_AND_SCRIPT_PROMPT.md").is_file()
        assert (folder / "SOURCE_NOTES.json").is_file()
        assert (folder / "VIDEO_ASSET_PLAN.md").is_file()

def test_rejects_pending_consensus_without_padding():
    package, chatgpt, claude, selection = fixture()
    selection["selection_status"] = "consensus_pending"
    selection["final_top_three_selected"] = False
    with pytest.raises(ValueError, match="explicit confirmed joint consensus"):
        pq.build_queue(package, chatgpt, claude, selection)

def test_rejects_missing_model_confirmation():
    package, chatgpt, claude, selection = fixture()
    selection["confirmations"]["claude"] = False
    with pytest.raises(ValueError, match="Both ChatGPT and Claude"):
        pq.build_queue(package, chatgpt, claude, selection)

def test_rejects_package_hash_mismatch():
    package, chatgpt, claude, selection = fixture()
    claude["package_hash"] = "wrong"
    with pytest.raises(ValueError, match="exact evaluation package hash"):
        pq.build_queue(package, chatgpt, claude, selection)

def test_rejects_vetoed_topic():
    package, chatgpt, claude, selection = fixture()
    claude["evaluations"][0]["source_veto"] = True
    with pytest.raises(ValueError, match="source veto"):
        pq.build_queue(package, chatgpt, claude, selection)

def test_rejects_unverified_topic():
    package, chatgpt, claude, selection = fixture()
    chatgpt["evaluations"][0]["fact_status"] = "unverified"
    with pytest.raises(ValueError, match="fact status"):
        pq.build_queue(package, chatgpt, claude, selection)

def test_rejects_material_score_gap():
    package, chatgpt, claude, selection = fixture()
    claude["evaluations"][0]["scores"]["curiosity_hook"]["score"] = 1
    with pytest.raises(ValueError, match="score disagreement"):
        pq.build_queue(package, chatgpt, claude, selection)

# Tests for the two-stage workflow: independent eligibility first, explicit joint decision second.
import pytest
import select_common_topics as sc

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
    topics = [{"id": f"T{i}", "title": f"Topic {i}"} for i in range(1, 6)]
    package = {
        "package_version": "1.0",
        "topics": topics,
        "topic_count": len(topics),
        "criteria": {
            "criteria": criteria,
            "source_rules": {"min_reliable_sources": 2},
            "selection": {"min_eligible_weighted_score": 3.5, "disagreement_gap_threshold": 2},
        },
        "rubric_status": "aligned",
    }
    import compare_evaluations as comparison
    package["package_hash"] = comparison.package_fingerprint(package)

    def model(name):
        evaluations = []
        for topic in topics:
            scores = {
                key: {"score": 4, "reason": "Evidence and format suitability reviewed."}
                for key in WEIGHTS
            }
            evaluations.append({
                "topic_id": topic["id"],
                "scores": scores,
                "source_veto": False,
                "independent_source_count": 2,
                "fact_status": "supported",
            })
        return {
            "model": name,
            "package_version": "1.0",
            "package_hash": package["package_hash"],
            "rubric_status": "aligned",
            "preferred_top_three": ["T1", "T2", "T3"],
            "evaluations": evaluations,
        }
    return package, model("chatgpt"), model("claude")

def test_independent_evaluations_only_prepare_deliberation_brief():
    package, chatgpt, claude = fixture()
    result = sc.select_common(package, chatgpt, claude)
    assert result["selection_status"] == "awaiting_joint_deliberation"
    assert result["final_top_three_selected"] is False
    assert result["automatic_selection_permitted"] is False
    assert result["selected_topics"] == []
    assert [row["topic_id"] for row in result["eligible_topics"]] == ["T1", "T2", "T3", "T4", "T5"]

def test_vetoed_topic_is_deferred_not_auto_selected():
    package, chatgpt, claude = fixture()
    claude["evaluations"][0]["source_veto"] = True
    claude["preferred_top_three"] = ["T2", "T3", "T4"]
    claude["preferred_top_three"] = ["T2", "T3", "T4"]
    result = sc.select_common(package, chatgpt, claude)
    assert result["selection_status"] == "awaiting_joint_deliberation"
    assert result["selected_topics"] == []
    assert "T1" in [row["topic_id"] for row in result["deferred_topics"]]

def test_material_score_gap_is_deferred():
    package, chatgpt, claude = fixture()
    claude["evaluations"][0]["scores"]["curiosity_hook"]["score"] = 1
    claude["preferred_top_three"] = ["T2", "T3", "T4"]
    claude["preferred_top_three"] = ["T2", "T3", "T4"]
    result = sc.select_common(package, chatgpt, claude)
    assert "T1" in [row["topic_id"] for row in result["deferred_topics"]]

def test_unverified_fact_is_deferred():
    package, chatgpt, claude = fixture()
    claude["evaluations"][0]["fact_status"] = "unverified"
    claude["preferred_top_three"] = ["T2", "T3", "T4"]
    claude["preferred_top_three"] = ["T2", "T3", "T4"]
    result = sc.select_common(package, chatgpt, claude)
    assert "T1" in [row["topic_id"] for row in result["deferred_topics"]]

def test_low_score_is_deferred():
    package, chatgpt, claude = fixture()
    for criterion in WEIGHTS:
        claude["evaluations"][0]["scores"][criterion]["score"] = 2
    claude["preferred_top_three"] = ["T2", "T3", "T4"]
    result = sc.select_common(package, chatgpt, claude)
    assert "T1" in [row["topic_id"] for row in result["deferred_topics"]]


def test_one_independent_source_is_deferred():
    package, chatgpt, claude = fixture()
    chatgpt["evaluations"][0]["independent_source_count"] = 1
    chatgpt["evaluations"][0]["source_veto"] = True
    chatgpt["preferred_top_three"] = ["T2", "T3", "T4"]
    result = sc.select_common(package, chatgpt, claude)
    assert "T1" in [row["topic_id"] for row in result["deferred_topics"]]

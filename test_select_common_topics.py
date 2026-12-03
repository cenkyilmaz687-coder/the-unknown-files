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


def fixture(count=4):
    criteria = {
        key: {
            "weight": weight,
            "direction": "lower_is_better" if key == "risk" else "higher_is_better",
        }
        for key, weight in WEIGHTS.items()
    }
    topics = [{"id": f"T{i+1}", "title": f"Topic {i+1}"} for i in range(count)]
    package = {
        "package_version": "1.0",
        "topics": topics,
        "topic_count": count,
        "criteria": {
            "criteria": criteria,
            "selection": {
                "min_eligible_weighted_score": 3.5,
                "final_selection_n": 3,
                "disagreement_gap_threshold": 2,
            },
        },
        "rubric_status": "aligned",
    }
    import compare_evaluations as ce
    package["package_hash"] = ce.package_fingerprint(package)

    def model(name):
        evaluations = []
        for topic in topics:
            scores = {
                key: {"score": 4, "reason": "supported by evidence"}
                for key in WEIGHTS
            }
            evaluations.append({
                "topic_id": topic["id"],
                "scores": scores,
                "source_veto": False,
                "independent_source_count": 1,
                "fact_status": "supported",
            })
        return {
            "model": name,
            "package_version": "1.0",
            "package_hash": package["package_hash"],
            "rubric_status": "aligned",
            "preferred_top_three": [topic["id"] for topic in topics[:min(3, count)]],
            "evaluations": evaluations,
        }

    return package, model("chatgpt"), model("claude")


def test_selects_three_jointly_eligible_topics():
    package, chatgpt, claude = fixture(4)
    result = sc.select_common(package, chatgpt, claude)
    assert result["selection_status"] == "top_three_selected"
    assert [x["topic_id"] for x in result["selected_topics"]] == ["T1", "T2", "T3"]
    assert result["counts"] == {
        "evaluated": 4, "eligible": 4, "selected": 3, "deferred": 0
    }


def test_either_model_veto_blocks_topic():
    package, chatgpt, claude = fixture(4)
    claude["evaluations"][0]["source_veto"] = True
    claude["preferred_top_three"] = ["T2", "T3", "T4"]
    result = sc.select_common(package, chatgpt, claude)
    assert "T1" not in [x["topic_id"] for x in result["selected_topics"]]
    assert result["counts"]["deferred"] == 1


def test_material_score_disagreement_blocks_topic():
    package, chatgpt, claude = fixture(4)
    claude["evaluations"][0]["scores"]["curiosity_hook"]["score"] = 1
    claude["preferred_top_three"] = ["T2", "T3", "T4"]
    result = sc.select_common(package, chatgpt, claude)
    assert "T1" not in [x["topic_id"] for x in result["selected_topics"]]


def test_unverified_fact_status_blocks_topic():
    package, chatgpt, claude = fixture(4)
    claude["evaluations"][0]["fact_status"] = "unverified"
    claude["preferred_top_three"] = ["T2", "T3", "T4"]
    result = sc.select_common(package, chatgpt, claude)
    assert "T1" not in [x["topic_id"] for x in result["selected_topics"]]


def test_fewer_than_three_are_not_padded():
    package, chatgpt, claude = fixture(2)
    result = sc.select_common(package, chatgpt, claude)
    assert result["selection_status"] == "fewer_than_three_eligible"
    assert len(result["selected_topics"]) == 2
    assert result["final_top_three_selected"] is False


def test_both_models_must_meet_score_threshold():
    package, chatgpt, claude = fixture(4)
    for criterion in WEIGHTS:
        claude["evaluations"][0]["scores"][criterion]["score"] = 2
    claude["preferred_top_three"] = ["T2", "T3", "T4"]
    result = sc.select_common(package, chatgpt, claude)
    assert "T1" not in [x["topic_id"] for x in result["selected_topics"]]

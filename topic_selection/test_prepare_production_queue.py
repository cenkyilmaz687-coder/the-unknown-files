import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
import prepare_production_queue as pq


def fixture():
    package = {"package_hash":"abc123","topics":[{"id":"T1","title":"A mystery","summary":"Short summary","sources":[{"url":"https://example.org","source_type":"independent_candidate"}]}]}
    def model(name):
        return {"model":name,"package_hash":"abc123","evaluations":[{"topic_id":"T1","source_veto":False,"independent_source_count":1,"fact_status":"supported"}]}
    selection = {"package_hash":"abc123","selection_status":"fewer_than_three_eligible","selected_topics":[{"topic_id":"T1","consensus_score":4.2}]}
    return package, model("chatgpt"), model("claude"), selection


def test_builds_source_gated_queue_and_prompts(tmp_path):
    package, chatgpt, claude, selection = fixture()
    queue = pq.build_files(*(tmp_path / name for name in ("package.json","chatgpt.json","claude.json","selection.json")), tmp_path / "out") if False else None
    paths = [tmp_path / name for name in ("package.json","chatgpt.json","claude.json","selection.json")]
    for path, data in zip(paths, (package,chatgpt,claude,selection)):
        path.write_text(json.dumps(data), encoding="utf-8")
    result = pq.build_files(*paths, tmp_path / "out")
    folder = tmp_path / "out" / "T1"
    assert result["selected_count"] == 1
    assert (folder / "RESEARCH_AND_SCRIPT_PROMPT.md").is_file()
    assert (folder / "SOURCE_REVIEW_REQUIRED.json").is_file()
    assert "pending_human_editor_review" in (tmp_path / "out" / "production_queue.json").read_text()
    assert "Do not render or publish" in (folder / "RESEARCH_AND_SCRIPT_PROMPT.md").read_text()


def test_rejects_package_hash_mismatch():
    package, chatgpt, claude, selection = fixture()
    claude["package_hash"] = "wrong"
    try:
        pq.build_queue(package, chatgpt, claude, selection)
    except ValueError as exc:
        assert "package hash" in str(exc)
    else:
        raise AssertionError("mismatched package must fail")


def test_rejects_vetoed_topic():
    package, chatgpt, claude, selection = fixture()
    claude["evaluations"][0]["source_veto"] = True
    try:
        pq.build_queue(package, chatgpt, claude, selection)
    except ValueError as exc:
        assert "Source veto" in str(exc)
    else:
        raise AssertionError("vetoed topic must fail")

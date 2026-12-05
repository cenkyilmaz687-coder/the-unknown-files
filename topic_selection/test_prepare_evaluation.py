import json
import prepare_evaluation as pe

def setup_files(tmp_path):
    topics={"schema_version":"1.0","topics":[{"id":"T001","title":"Mystery","summary":"Test","sources":[
    {"url":"https://example.org/a","publisher":"Example","claim_supported":"Pending review","link_check":"ok","source_type":"independent_candidate"},
    {"url":"https://rss.example.org/a","publisher":"RSS","claim_supported":"Discovery only","link_check":"ok","source_type":"rss_discovery"}]}]}
    criteria={"schema_version":"1.0","score_scale":{"min":1,"max":5},"top_n":3,"criteria":{
    "source_verifiability":{"label_tr":"Kaynak","weight":0.25,"direction":"higher_is_better"},
    "curiosity_hook":{"label_tr":"Hook","weight":0.20,"direction":"higher_is_better"},
    "shorts_fit":{"label_tr":"Shorts","weight":0.15,"direction":"higher_is_better"},
    "visual_potential":{"label_tr":"Visual","weight":0.15,"direction":"higher_is_better"},
    "originality":{"label_tr":"Originality","weight":0.10,"direction":"higher_is_better"},
    "bilingual_fit":{"label_tr":"Bilingual","weight":0.10,"direction":"higher_is_better"},
    "risk":{"label_tr":"Risk","weight":0.05,"direction":"lower_is_better"}}}
    tp=tmp_path/"topics.json"; cp=tmp_path/"criteria.json"
    tp.write_text(json.dumps(topics),encoding="utf-8"); cp.write_text(json.dumps(criteria),encoding="utf-8")
    return tp,cp

def test_build_creates_both_model_prompts_and_common_data(tmp_path):
    tp,cp=setup_files(tmp_path); out=tmp_path/"out"
    assert pe.build(tp,cp,out)==1
    data=json.loads((out/"evaluation_package.json").read_text(encoding="utf-8"))
    assert data["topic_count"]==1 and data["rubric_status"]=="aligned"
    assert data["topics"][0]["sources"][1]["source_type"]=="rss_discovery"
    for name in pe.OUTPUTS.values():
        prompt=(out/name).read_text(encoding="utf-8")
        assert "RSS records are discovery leads only" in prompt
        assert "seven configured criteria" in prompt

def test_rubric_exactly_matches_owner_decision():
    assert set(pe.EXPECTED_WEIGHTS)=={"source_verifiability","curiosity_hook","shorts_fit","visual_potential","originality","bilingual_fit","risk"}
    assert sum(pe.EXPECTED_WEIGHTS.values())==1.0

def test_wrong_weights_rejected(tmp_path):
    tp,cp=setup_files(tmp_path); doc=json.loads(cp.read_text()); doc["criteria"]["risk"]["weight"]=0.10
    cp.write_text(json.dumps(doc))
    try: pe.validate_inputs(json.loads(tp.read_text()),json.loads(cp.read_text()))
    except ValueError as e: assert "kararlaştırılmış ağırlık" in str(e)
    else: raise AssertionError("wrong weights must fail")

def test_duplicate_topic_ids_rejected(tmp_path):
    tp,cp=setup_files(tmp_path); doc=json.loads(tp.read_text()); doc["topics"].append(doc["topics"][0]); tp.write_text(json.dumps(doc))
    try: pe.validate_inputs(json.loads(tp.read_text()),json.loads(cp.read_text()))
    except ValueError as e: assert "tekrarlanamaz" in str(e)
    else: raise AssertionError("duplicate IDs must fail")

def test_weights_must_sum_to_one(tmp_path):
    tp,cp=setup_files(tmp_path); doc=json.loads(cp.read_text()); doc["criteria"]["risk"]["weight"]=0.10
    cp.write_text(json.dumps(doc))
    try: pe.validate_inputs(json.loads(tp.read_text()),json.loads(cp.read_text()))
    except ValueError as e: assert "kararlaştırılmış ağırlık" in str(e)
    else: raise AssertionError("invalid weights must fail")


def test_dynamic_topic_counts_5_18_25_30(tmp_path):
    tp,cp=setup_files(tmp_path)
    original=json.loads(tp.read_text(encoding="utf-8"))
    for count in (5,18,25,30):
        topics=[]
        for i in range(count):
            topic=dict(original["topics"][0])
            topic["id"]=f"TOPIC_{i+1:03d}"
            topic["title"]=f"Dynamic topic {i+1}"
            topics.append(topic)
        tp.write_text(json.dumps({"schema_version":"1.0","topics":topics}),encoding="utf-8")
        out=tmp_path/f"out_{count}"
        assert pe.build(tp,cp,out)==count
        package=json.loads((out/"evaluation_package.json").read_text(encoding="utf-8"))
        assert package["topic_count"]==count
        assert len(package["topics"])==count
        assert len(package["package_hash"])==64
        for prompt_name in pe.OUTPUTS.values():
            prompt=(out/prompt_name).read_text(encoding="utf-8")
            assert "Never assume 18 or another fixed count" in prompt
            assert package["package_hash"] not in prompt

def test_claude_prompt_allows_only_two_read_only_handoff_files(tmp_path):
    tp, cp = setup_files(tmp_path)
    out = tmp_path / "out"
    assert pe.build(tp, cp, out) == 1
    prompt = (out / pe.OUTPUTS["claude"]).read_text(encoding="utf-8")
    assert "topic_selection/manual_evaluations/evaluation_package.json" in prompt
    assert "topic_selection/manual_evaluations/CLAUDE_EVALUATION_PROMPT.md" in prompt
    assert "Do NOT list directories or inspect any other repository file" in prompt
    assert "Do NOT edit, create, upload, delete, commit, push or modify any repository file" in prompt
    assert "Do NOT access the GitHub repository" not in prompt


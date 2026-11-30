import json
import prepare_evaluation as pe

def setup_files(tmp_path):
    topics={"schema_version":"1.0","topics":[{"id":"T001","title":"Mystery","summary":"Test","sources":[
    {"url":"https://example.org/a","publisher":"Example","claim_supported":"Pending review","link_check":"ok","source_type":"independent_candidate"},
    {"url":"https://rss.example.org/a","publisher":"RSS","claim_supported":"Discovery only","link_check":"ok","source_type":"rss_discovery"}]}]}
    criteria={"schema_version":"1.0","criteria":{"source":{"label_tr":"Kaynak","weight":0.6,"direction":"higher_is_better"},"risk":{"label_tr":"Risk","weight":0.4,"direction":"lower_is_better"}}}
    tp=tmp_path/"topics.json"; cp=tmp_path/"criteria.json"
    tp.write_text(json.dumps(topics),encoding="utf-8"); cp.write_text(json.dumps(criteria),encoding="utf-8")
    return tp,cp

def test_build_creates_both_model_prompts_and_common_data(tmp_path):
    tp,cp=setup_files(tmp_path); out=tmp_path/"out"
    assert pe.build(tp,cp,out)==1
    data=json.loads((out/"evaluation_package.json").read_text(encoding="utf-8"))
    assert data["topic_count"]==1 and data["rubric_status"]=="needs_owner_alignment"
    assert data["topics"][0]["sources"][1]["source_type"]=="rss_discovery"
    for name in pe.OUTPUTS.values():
        prompt=(out/name).read_text(encoding="utf-8")
        assert "RSS records are discovery leads only" in prompt
        assert "Do not produce weighted final rankings" in prompt

def test_rubric_mismatch_explicit():
    doc={"criteria":{"one":{},"two":{}}}
    notice=pe.rubric_notice(doc)
    assert "7-part rubric" in notice and "MUST NOT" in notice

def test_duplicate_topic_ids_rejected(tmp_path):
    tp,cp=setup_files(tmp_path); doc=json.loads(tp.read_text())
    doc["topics"].append(doc["topics"][0]); tp.write_text(json.dumps(doc))
    try: pe.validate_inputs(json.loads(tp.read_text()),json.loads(cp.read_text()))
    except ValueError as e: assert "tekrarlanamaz" in str(e)
    else: raise AssertionError("duplicate IDs must fail")

def test_weights_must_sum_to_one(tmp_path):
    tp,cp=setup_files(tmp_path); doc=json.loads(cp.read_text()); doc["criteria"]["risk"]["weight"]=0.5
    cp.write_text(json.dumps(doc))
    try: pe.validate_inputs(json.loads(tp.read_text()),json.loads(cp.read_text()))
    except ValueError as e: assert "toplamı 1.0" in str(e)
    else: raise AssertionError("invalid weights must fail")

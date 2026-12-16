import compare_evaluations as ce

def fixture(topic_count=1):
    weights={"source_verifiability":0.25,"curiosity_hook":0.20,"shorts_fit":0.15,"visual_potential":0.15,"originality":0.10,"bilingual_fit":0.10,"risk":0.05}
    criteria={k:{"weight":w,"direction":"lower_is_better" if k=="risk" else "higher_is_better"} for k,w in weights.items()}
    topics=[{"id":f"T{i+1}","title":f"Mystery {i+1}"} for i in range(topic_count)]
    package={"package_version":"1.0","topics":topics,"topic_count":topic_count,"criteria":{"criteria":criteria,"source_rules":{"min_reliable_sources":2},"selection":{"disagreement_gap_threshold":2}},"rubric_status":"aligned"}
    package["package_hash"]=ce.package_fingerprint(package)
    def model(name,veto=False):
        scores={k:{"score":4,"reason":"evidence based"} for k in weights}
        rows=[{"topic_id":topic["id"],"scores":scores,"source_veto":veto,"independent_source_count":2,"fact_status":"partially_supported"} for topic in topics]
        eligible=[] if veto else topics
        preferred=[topic["id"] for topic in eligible[:3]]
        return {"model":name,"package_version":"1.0","package_hash":package["package_hash"],"rubric_status":"aligned","preferred_top_three":preferred,"evaluations":rows}
    return package,model("chatgpt"),model("claude",True)

def test_comparison_never_selects_final_top_three():
    p,a,b=fixture(); result=ce.compare(p,a,b)
    assert result["rubric_status"]=="aligned"
    assert result["final_ranking_permitted"] is False
    assert result["final_top_three_selected"] is False
    assert result["results"][0]["source_veto"]["blocked"] is True

def test_weighted_average_uses_configured_weights_and_orients_risk():
    p,a,b=fixture(); a["evaluations"][0]["scores"]["risk"]["score"]=5
    result=ce.compare(p,a,b)
    assert result["results"][0]["chatgpt_diagnostic_average"]==3.85

def test_weighted_average_reflects_criterion_weight():
    p,a,b=fixture()
    a["evaluations"][0]["scores"]["source_verifiability"]["score"]=5
    result=ce.compare(p,a,b)
    assert result["results"][0]["chatgpt_diagnostic_average"]==4.15

def test_missing_topic_evaluation_rejected():
    p,a,b=fixture(); b["evaluations"]=[]
    try: ce.compare(p,a,b)
    except ValueError as e: assert "değerlendirme sayısı" in str(e)
    else: raise AssertionError("missing evaluation must fail")

def test_invalid_score_rejected():
    p,a,b=fixture(); a["evaluations"][0]["scores"]["shorts_fit"]["score"]=8
    try: ce.compare(p,a,b)
    except ValueError as e: assert "1-5 tam sayı" in str(e)
    else: raise AssertionError("out of range score must fail")

def test_fewer_than_two_independent_sources_requires_veto():
    p,a,b=fixture(); a["evaluations"][0]["independent_source_count"]=1; a["evaluations"][0]["source_veto"]=False
    try: ce.compare(p,a,b)
    except ValueError as e: assert "2 bağımsız kaynak" in str(e)
    else: raise AssertionError("one source must require veto")

def test_dynamic_topic_counts_5_18_25_30_compare_by_topic_id():
    for count in (5,18,25,30):
        package,chatgpt,claude=fixture(count)
        result=ce.compare(package,chatgpt,claude)
        assert len(result["results"])==count
        assert [row["topic_id"] for row in result["results"]]==[f"T{i+1}" for i in range(count)]

def test_different_package_hash_is_rejected():
    package,chatgpt,claude=fixture(5)
    claude["package_hash"]="0"*64
    try: ce.compare(package,chatgpt,claude)
    except ValueError as e: assert "aynı konu paketi" in str(e)
    else: raise AssertionError("different package hash must fail")

def test_package_topic_count_mismatch_is_rejected():
    package,chatgpt,claude=fixture(5)
    package["topic_count"]=18
    try: ce.compare(package,chatgpt,claude)
    except ValueError as e: assert "gerçek konu sayısıyla" in str(e)
    else: raise AssertionError("topic_count mismatch must fail")

def test_duplicate_package_topic_ids_are_rejected():
    package,chatgpt,claude=fixture(5)
    package["topics"][1]["id"]=package["topics"][0]["id"]
    package["package_hash"]=ce.package_fingerprint(package)
    try: ce.compare(package,chatgpt,claude)
    except ValueError as e: assert "tekrarlanan topic_id" in str(e)
    else: raise AssertionError("duplicate package topic ids must fail")

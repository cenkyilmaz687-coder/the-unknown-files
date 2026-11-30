import compare_evaluations as ce

def fixture():
    keys={"source_verifiability","curiosity_hook","shorts_fit","visual_potential","originality","bilingual_fit","risk"}
    criteria={k:{"direction":"lower_is_better" if k=="risk" else "higher_is_better"} for k in keys}
    package={"topics":[{"id":"T1","title":"Mystery"}],"criteria":{"criteria":criteria,"selection":{"disagreement_gap_threshold":2}}}
    def model(name,veto=False):
        scores={k:{"score":3,"reason":"evidence based"} for k in keys}
        return {"model":name,"package_version":"1.0","rubric_status":"aligned","evaluations":[{
        "topic_id":"T1","scores":scores,"source_veto":veto,"independent_source_count":1,"fact_status":"partially_supported"}]}
    return package,model("chatgpt"),model("claude",True)

def test_comparison_never_selects_final_top_three():
    p,a,b=fixture(); result=ce.compare(p,a,b)
    assert result["rubric_status"]=="aligned"
    assert result["final_ranking_permitted"] is False
    assert result["final_top_three_selected"] is False
    assert result["results"][0]["source_veto"]["blocked"] is True

def test_lower_is_better_is_reversed_for_diagnostic_average():
    p,a,b=fixture(); a["evaluations"][0]["scores"]["risk"]["score"]=5
    result=ce.compare(p,a,b)
    assert result["results"][0]["chatgpt_diagnostic_average"]==2.714

def test_missing_topic_evaluation_rejected():
    p,a,b=fixture(); b["evaluations"]=[]
    try: ce.compare(p,a,b)
    except ValueError as e: assert "tam bir değerlendirme" in str(e)
    else: raise AssertionError("missing evaluation must fail")

def test_invalid_score_rejected():
    p,a,b=fixture(); a["evaluations"][0]["scores"]["shorts_fit"]["score"]=8
    try: ce.compare(p,a,b)
    except ValueError as e: assert "1-5 tam sayı" in str(e)
    else: raise AssertionError("out of range score must fail")

def test_zero_independent_sources_requires_veto():
    p,a,b=fixture(); a["evaluations"][0]["independent_source_count"]=0; a["evaluations"][0]["source_veto"]=False
    try: ce.compare(p,a,b)
    except ValueError as e: assert "source_veto=true" in str(e)
    else: raise AssertionError("zero sources must require veto")

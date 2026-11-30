import compare_evaluations as ce

def fixture():
    package={"topics":[{"id":"T1","title":"Mystery"}],"criteria":{"criteria":{"hook":{"direction":"higher_is_better"},"risk":{"direction":"lower_is_better"}},"selection":{"disagreement_gap_threshold":2}}}
    def model(name,veto=False):
        return {"model":name,"package_version":"1.0","rubric_status":"needs_owner_alignment","evaluations":[{
        "topic_id":"T1","scores":{"hook":{"score":4,"reason":"strong hook"},"risk":{"score":3,"reason":"moderate risk"}},
        "shorts_fit":4,"source_veto":veto,"independent_source_count":1,"fact_status":"partially_supported"}]}
    return package,model("chatgpt"),model("claude",True)

def test_comparison_never_selects_final_top_three():
    p,a,b=fixture(); result=ce.compare(p,a,b)
    assert result["final_ranking_permitted"] is False
    assert result["final_top_three_selected"] is False
    assert result["results"][0]["source_veto"]["blocked"] is True

def test_lower_is_better_is_reversed_for_diagnostic_average():
    p,a,b=fixture(); result=ce.compare(p,a,b)
    assert result["results"][0]["chatgpt_diagnostic_average"]==3.5

def test_missing_topic_evaluation_rejected():
    p,a,b=fixture(); b["evaluations"]=[]
    try: ce.compare(p,a,b)
    except ValueError as e: assert "tam bir değerlendirme" in str(e)
    else: raise AssertionError("missing evaluation must fail")

def test_invalid_score_rejected():
    p,a,b=fixture(); a["evaluations"][0]["scores"]["hook"]["score"]=8
    try: ce.compare(p,a,b)
    except ValueError as e: assert "1-5 tam sayı" in str(e)
    else: raise AssertionError("out of range score must fail")

def test_zero_independent_sources_requires_veto():
    p,a,b=fixture()
    a["evaluations"][0]["independent_source_count"]=0
    a["evaluations"][0]["source_veto"]=False
    try: ce.compare(p,a,b)
    except ValueError as e: assert "source_veto=true" in str(e)
    else: raise AssertionError("zero sources must require veto")

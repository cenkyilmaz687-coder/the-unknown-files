# Consensus tests enforce exact shared top-three overlap; no score-based fallback.
import select_common_topics as sc
WEIGHTS={"source_verifiability":0.25,"curiosity_hook":0.20,"shorts_fit":0.15,"visual_potential":0.15,"originality":0.10,"bilingual_fit":0.10,"risk":0.05}
def fixture(count=5):
    criteria={k:{"weight":w,"direction":"lower_is_better" if k=="risk" else "higher_is_better"} for k,w in WEIGHTS.items()}
    topics=[{"id":f"T{i+1}","title":f"Topic {i+1}"} for i in range(count)]
    package={"package_version":"1.0","topics":topics,"topic_count":count,"criteria":{"criteria":criteria,"selection":{"min_eligible_weighted_score":3.5,"final_selection_n":3,"disagreement_gap_threshold":2}},"rubric_status":"aligned"}
    import compare_evaluations as ce
    package["package_hash"]=ce.package_fingerprint(package)
    def model(name,preferred=None):
        rows=[]
        for topic in topics:
            scores={k:{"score":4,"reason":"supported by evidence"} for k in WEIGHTS}
            rows.append({"topic_id":topic["id"],"scores":scores,"source_veto":False,"independent_source_count":1,"fact_status":"supported"})
        return {"model":name,"package_version":"1.0","package_hash":package["package_hash"],"rubric_status":"aligned","preferred_top_three":preferred if preferred is not None else [t["id"] for t in topics[:3]],"evaluations":rows}
    return package,model("chatgpt"),model("claude")
def test_selects_only_exact_three_shared_topics():
    p,a,b=fixture(); r=sc.select_common(p,a,b)
    assert r["selection_status"]=="consensus_confirmed" and [x["topic_id"] for x in r["selected_topics"]]==["T1","T2","T3"]
    assert r["automatic_selection_permitted"] is True
def test_partial_overlap_is_not_padded():
    p,a,b=fixture(); b["preferred_top_three"]=["T1","T2","T4"]; r=sc.select_common(p,a,b)
    assert r["selection_status"]=="consensus_incomplete" and r["selected_topics"]==[] and r["counts"]["shared"]==2
def test_no_overlap_returns_no_selection():
    p,a,b=fixture(); b["preferred_top_three"]=["T3","T4","T5"]; r=sc.select_common(p,a,b)
    assert r["selection_status"]=="consensus_incomplete" and r["selected_topics"]==[]
def test_either_model_veto_blocks_consensus():
    p,a,b=fixture(); b["evaluations"][0]["source_veto"]=True; b["preferred_top_three"]=["T2","T3","T4"]
    r=sc.select_common(p,a,b); assert r["selection_status"]=="consensus_incomplete" and r["selected_topics"]==[]
def test_material_score_disagreement_blocks_consensus():
    p,a,b=fixture(); b["evaluations"][0]["scores"]["curiosity_hook"]["score"]=1; b["preferred_top_three"]=["T2","T3","T4"]
    r=sc.select_common(p,a,b); assert r["selection_status"]=="consensus_incomplete" and r["selected_topics"]==[]
def test_unverified_fact_status_blocks_consensus():
    p,a,b=fixture(); b["evaluations"][0]["fact_status"]="unverified"; b["preferred_top_three"]=["T2","T3","T4"]
    r=sc.select_common(p,a,b); assert r["selection_status"]=="consensus_incomplete" and r["selected_topics"]==[]
def test_both_models_must_meet_score_threshold():
    p,a,b=fixture()
    for k in WEIGHTS: b["evaluations"][0]["scores"][k]["score"]=2
    b["preferred_top_three"]=["T2","T3","T4"]; r=sc.select_common(p,a,b)
    assert r["selection_status"]=="consensus_incomplete" and r["selected_topics"]==[]

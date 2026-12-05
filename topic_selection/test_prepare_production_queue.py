import json, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
import prepare_production_queue as pq
def fixture():
    topics=[{"id":f"T{i}","title":f"Mystery {i}","summary":"Summary","sources":[{"url":f"https://example.org/{i}","source_type":"independent_candidate"}]} for i in (1,2,3)]
    package={"package_hash":"abc123","topics":topics}
    def model(name):
        return {"model":name,"package_hash":"abc123","preferred_top_three":["T1","T2","T3"],"evaluations":[{"topic_id":f"T{i}","source_veto":False,"independent_source_count":1,"fact_status":"supported"} for i in (1,2,3)]}
    selection={"package_hash":"abc123","selection_status":"consensus_confirmed","final_top_three_selected":True,"selected_topics":[{"topic_id":f"T{i}","consensus_score":4.2} for i in (1,2,3)]}
    return package,model("chatgpt"),model("claude"),selection
def test_builds_queue_only_for_exact_three_shared_topics(tmp_path):
    p,a,b,s=fixture(); paths=[tmp_path/n for n in ("p.json","a.json","b.json","s.json")]
    for path,data in zip(paths,(p,a,b,s)): path.write_text(json.dumps(data),encoding="utf-8")
    result=pq.build_files(*paths,tmp_path/"out"); assert result["selected_count"]==3
    for tid in ("T1","T2","T3"):
        folder=tmp_path/"out"/tid
        assert (folder/"RESEARCH_AND_SCRIPT_PROMPT.md").is_file()
        assert (folder/"SOURCE_NOTES.json").is_file()
def test_rejects_incomplete_consensus_without_padding():
    p,a,b,s=fixture(); s["selection_status"]="consensus_incomplete"; s["final_top_three_selected"]=False; s["selected_topics"]=[]
    try: pq.build_queue(p,a,b,s)
    except ValueError as e: assert "confirmed exact three-topic" in str(e)
    else: raise AssertionError("incomplete consensus must not create queue")
def test_rejects_package_hash_mismatch():
    p,a,b,s=fixture(); b["package_hash"]="wrong"
    try: pq.build_queue(p,a,b,s)
    except ValueError as e: assert "package hash" in str(e)
    else: raise AssertionError("mismatched package must fail")
def test_rejects_vetoed_topic():
    p,a,b,s=fixture(); b["evaluations"][0]["source_veto"]=True
    try: pq.build_queue(p,a,b,s)
    except ValueError as e: assert "Source veto" in str(e)
    else: raise AssertionError("vetoed topic must fail")

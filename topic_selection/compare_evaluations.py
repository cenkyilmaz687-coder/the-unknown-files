from __future__ import annotations
import argparse, json
from pathlib import Path

def load(path):
    with Path(path).open("r",encoding="utf-8") as f: return json.load(f)

def validate(doc,expected_model,topic_ids,criteria):
    if not isinstance(doc,dict) or doc.get("package_version")!="1.0": raise ValueError(f"{expected_model}: package_version geçersiz")
    if doc.get("model")!=expected_model: raise ValueError(f"Model etiketi {expected_model} olmalı")
    if doc.get("rubric_status")!="needs_owner_alignment": raise ValueError("Rubric status beklenen değerde değil")
    rows=doc.get("evaluations")
    if not isinstance(rows,list): raise ValueError("evaluations liste olmalı")
    found={}
    for row in rows:
        if not isinstance(row,dict): raise ValueError("Evaluation nesnesi geçersiz")
        tid=row.get("topic_id")
        if tid not in topic_ids or tid in found: raise ValueError(f"Bilinmeyen veya tekrarlanan topic_id: {tid}")
        scores=row.get("scores")
        if not isinstance(scores,dict) or set(scores)!=set(criteria): raise ValueError(f"{tid}: kriter anahtarları eksik/fazla")
        for key,item in scores.items():
            if not isinstance(item,dict): raise ValueError(f"{tid}/{key}: score nesnesi gerekli")
            score=item.get("score")
            if not isinstance(score,int) or isinstance(score,bool) or not 1<=score<=5: raise ValueError(f"{tid}/{key}: score 1-5 tam sayı olmalı")
            if not isinstance(item.get("reason"),str) or not item["reason"].strip(): raise ValueError(f"{tid}/{key}: reason gerekli")
        shorts=row.get("shorts_fit")
        if not isinstance(shorts,int) or isinstance(shorts,bool) or not 1<=shorts<=5: raise ValueError(f"{tid}: shorts_fit 1-5 olmalı")
        if not isinstance(row.get("source_veto"),bool): raise ValueError(f"{tid}: source_veto boolean olmalı")
        count=row.get("independent_source_count")
        if not isinstance(count,int) or isinstance(count,bool) or count<0: raise ValueError(f"{tid}: independent_source_count geçersiz")
        if row.get("fact_status") not in {"supported","partially_supported","disputed","unverified"}: raise ValueError(f"{tid}: fact_status geçersiz")
        if count == 0 and row["source_veto"] is not True: raise ValueError(f"{tid}: doğrulanmış bağımsız kaynak sayısı 0 ise source_veto=true olmalı")
        found[tid]=row
    if set(found)!=set(topic_ids): raise ValueError("Her konu için tam bir değerlendirme gerekli")
    return found

def oriented_average(row,criteria):
    values=[]
    for key,item in criteria.items():
        score=row["scores"][key]["score"]
        values.append(6-score if item["direction"]=="lower_is_better" else score)
    return round(sum(values)/len(values),3)

def compare(package,chatgpt,claude):
    topics=package.get("topics",[])
    topic_ids=[t["id"] for t in topics]
    criteria=package["criteria"]["criteria"]
    a=validate(chatgpt,"chatgpt",topic_ids,criteria)
    b=validate(claude,"claude",topic_ids,criteria)
    threshold=package["criteria"].get("selection",{}).get("disagreement_gap_threshold",2)
    results=[]
    for topic in topics:
        tid=topic["id"]; x=a[tid]; y=b[tid]
        gaps={k:abs(x["scores"][k]["score"]-y["scores"][k]["score"]) for k in criteria}
        veto=x["source_veto"] or y["source_veto"] or x["independent_source_count"] < 1 or y["independent_source_count"] < 1
        results.append({
            "topic_id":tid,"title":topic.get("title",""),
            "chatgpt_diagnostic_average":oriented_average(x,criteria),
            "claude_diagnostic_average":oriented_average(y,criteria),
            "shorts_fit":{"chatgpt":x["shorts_fit"],"claude":y["shorts_fit"]},
            "source_veto":{"chatgpt":x["source_veto"],"claude":y["source_veto"],"blocked":veto,"reason":"At least one model vetoed or reported zero substantiated independent sources"},
            "independent_source_count":{"chatgpt":x["independent_source_count"],"claude":y["independent_source_count"]},
            "fact_status":{"chatgpt":x["fact_status"],"claude":y["fact_status"]},
            "criterion_gaps":gaps,
            "disagreement":any(g>=threshold for g in gaps.values()),
            "decision_status":"source_veto_pending_human_review" if veto else "rubric_alignment_and_human_review_pending"
        })
    return {"comparison_version":"1.0","rubric_status":"needs_owner_alignment","final_ranking_permitted":False,
    "final_top_three_selected":False,"disagreement_gap_threshold":threshold,"results":results,
    "mandatory_next_step":"Resolve rubric with project owner; complete human source review. Model opinions are not editorial approval."}

def render_markdown(doc):
    lines=["# THE UNKNOWN FILES — Model Comparison (Diagnostic Only)","","Rubric alignment is unresolved. This report does not rank topics or select a top three.","",
    "| Topic ID | ChatGPT avg | Claude avg | ChatGPT veto | Claude veto | Disagreement | Status |",
    "|---|---:|---:|---|---|---|---|"]
    for r in doc["results"]:
        lines.append("| "+r["topic_id"]+" | "+str(r["chatgpt_diagnostic_average"])+" | "+str(r["claude_diagnostic_average"])+" | "+
        str(r["source_veto"]["chatgpt"])+" | "+str(r["source_veto"]["claude"])+" | "+str(r["disagreement"])+" | "+r["decision_status"]+" |")
    lines.extend(["","No final ranking is permitted. A veto from either model blocks a topic pending source review.",""])
    return "\n".join(lines)

def build(package_path,chatgpt_path,claude_path,out_dir):
    package=load(package_path); a=load(chatgpt_path); b=load(claude_path)
    result=compare(package,a,b)
    out=Path(out_dir); out.mkdir(parents=True,exist_ok=True)
    (out/"model_comparison.json").write_text(json.dumps(result,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
    (out/"model_comparison.md").write_text(render_markdown(result),encoding="utf-8")
    print(f"Validated independent model evaluations: {len(result['results'])} topics")
    print("Final ranking: BLOCKED pending rubric alignment and human source approval")
    return result

def main(argv=None):
    p=argparse.ArgumentParser()
    p.add_argument("--package",type=Path,default=Path("topic_selection/data/model_evaluations/evaluation_package.json"))
    p.add_argument("--chatgpt",type=Path,required=True)
    p.add_argument("--claude",type=Path,required=True)
    p.add_argument("--out",type=Path,default=Path("topic_selection/data/model_evaluations/comparison"))
    a=p.parse_args(argv); build(a.package,a.chatgpt,a.claude,a.out); return 0

if __name__=="__main__": raise SystemExit(main())

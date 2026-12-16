from __future__ import annotations
import argparse, json, hashlib
from pathlib import Path

MIN_INDEPENDENT_RELIABLE_SOURCES = 2

def load(path):
    with Path(path).open("r",encoding="utf-8") as f: return json.load(f)

def validate(doc,expected_model,topic_ids,criteria,expected_package_hash,min_independent_sources=MIN_INDEPENDENT_RELIABLE_SOURCES):
    if not isinstance(doc,dict) or doc.get("package_version")!="1.0": raise ValueError(f"{expected_model}: package_version geçersiz")
    if doc.get("package_hash")!=expected_package_hash: raise ValueError(f"{expected_model}: package_hash farklı; aynı konu paketi değerlendirilmemiş")
    if doc.get("model")!=expected_model: raise ValueError(f"Model etiketi {expected_model} olmalı")
    if doc.get("rubric_status")!="aligned": raise ValueError("Rubric status aligned olmalı")
    preferred=doc.get("preferred_top_three")
    if not isinstance(preferred,list) or len(preferred)>3 or len(set(preferred))!=len(preferred):
        raise ValueError(f"{expected_model}: preferred_top_three en fazla 3 farklı topic_id içermeli")
    if any(not isinstance(tid,str) or tid not in topic_ids for tid in preferred):
        raise ValueError(f"{expected_model}: preferred_top_three bilinmeyen topic_id içeriyor")
    rows=doc.get("evaluations")
    if not isinstance(rows,list): raise ValueError("evaluations liste olmalı")
    if len(rows)!=len(topic_ids): raise ValueError(f"{expected_model}: değerlendirme sayısı paket konu sayısıyla eşleşmiyor")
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
        if not isinstance(row.get("source_veto"),bool): raise ValueError(f"{tid}: source_veto boolean olmalı")
        count=row.get("independent_source_count")
        if not isinstance(count,int) or isinstance(count,bool) or count<0: raise ValueError(f"{tid}: independent_source_count geçersiz")
        if row.get("fact_status") not in {"supported","partially_supported","disputed","unverified"}: raise ValueError(f"{tid}: fact_status geçersiz")
        if count < min_independent_sources and row["source_veto"] is not True: raise ValueError(f"{tid}: {min_independent_sources} bağımsız kaynak eşiğinin altındaysa source_veto=true olmalı")
        found[tid]=row
    if set(found)!=set(topic_ids): raise ValueError("Her konu için tam bir değerlendirme gerekli")
    eligible_ids=[]
    for tid,row in found.items():
        if not row.get("source_veto") and row.get("independent_source_count",0)>=min_independent_sources and row.get("fact_status") not in {"disputed","unverified"} and oriented_average(row,criteria)>=3.5:
            eligible_ids.append(tid)
    expected_preferred_count=min(3,len(eligible_ids))
    if len(preferred)!=expected_preferred_count:
        raise ValueError(f"{expected_model}: uygun konu sayısına göre preferred_top_three tam olarak {expected_preferred_count} seçim içermeli")
    for tid in preferred:
        if tid not in eligible_ids:
            raise ValueError(f"{expected_model}: veto/uygunsuz/düşük puanlı konu ilk üçe alınamaz: {tid}")
    return found

def oriented_average(row,criteria):
    """Return a weighted diagnostic score, orienting lower-is-better criteria."""
    weighted_total=0.0
    total_weight=0.0
    for key,item in criteria.items():
        weight=item.get("weight")
        if not isinstance(weight,(int,float)) or isinstance(weight,bool) or weight<0:
            raise ValueError(f"{key}: kriter ağırlığı geçersiz")
        score=row["scores"][key]["score"]
        effective_score=6-score if item["direction"]=="lower_is_better" else score
        weighted_total += effective_score*weight
        total_weight += weight
    if total_weight <= 0:
        raise ValueError("Kriter ağırlıklarının toplamı sıfırdan büyük olmalı")
    return round(weighted_total/total_weight,3)

def package_fingerprint(package):
    identity={key:package[key] for key in ("package_version","topics","criteria","rubric_status","topic_count")}
    canonical=json.dumps(identity,ensure_ascii=False,sort_keys=True,separators=(",",":"))
    return hashlib.sha256(canonical.encode("utf-8")).hexdigest()

def compare(package,chatgpt,claude):
    if not isinstance(package,dict) or package.get("package_version")!="1.0":
        raise ValueError("evaluation_package.json package_version geçersiz")
    topics=package.get("topics")
    if not isinstance(topics,list) or not topics:
        raise ValueError("Paket boş olmayan topics listesi içermeli")
    topic_ids=[]
    for topic in topics:
        if not isinstance(topic,dict) or not isinstance(topic.get("id"),str) or not topic["id"].strip():
            raise ValueError("Paket içinde geçersiz konu veya topic_id var")
        topic_ids.append(topic["id"].strip())
    if len(set(topic_ids))!=len(topic_ids):
        raise ValueError("Paket içinde tekrarlanan topic_id var")
    if package.get("topic_count")!=len(topic_ids):
        raise ValueError("topic_count, topics listesindeki gerçek konu sayısıyla eşleşmiyor")
    if package.get("rubric_status")!="aligned":
        raise ValueError("Paket rubric_status aligned olmalı")
    criteria=package.get("criteria",{}).get("criteria")
    if not isinstance(criteria,dict) or not criteria:
        raise ValueError("Paket kriterleri eksik")
    expected_hash=package_fingerprint(package)
    if package.get("package_hash")!=expected_hash:
        raise ValueError("evaluation_package.json package_hash doğrulaması başarısız")
    package_minimum = package.get("criteria", {}).get("source_rules", {}).get("min_reliable_sources", MIN_INDEPENDENT_RELIABLE_SOURCES)
    if not isinstance(package_minimum, int) or isinstance(package_minimum, bool) or package_minimum < 1:
        raise ValueError("min_reliable_sources geçersiz")
    min_independent_sources = max(MIN_INDEPENDENT_RELIABLE_SOURCES, package_minimum)
    a=validate(chatgpt,"chatgpt",topic_ids,criteria,expected_hash,min_independent_sources)
    b=validate(claude,"claude",topic_ids,criteria,expected_hash,min_independent_sources)
    threshold=package["criteria"].get("selection",{}).get("disagreement_gap_threshold",2)
    results=[]
    for topic in topics:
        tid=topic["id"]; x=a[tid]; y=b[tid]
        gaps={k:abs(x["scores"][k]["score"]-y["scores"][k]["score"]) for k in criteria}
        veto=x["source_veto"] or y["source_veto"] or x["independent_source_count"] < min_independent_sources or y["independent_source_count"] < min_independent_sources
        results.append({
            "topic_id":tid,"title":topic.get("title",""),
            "chatgpt_diagnostic_average":oriented_average(x,criteria),
            "claude_diagnostic_average":oriented_average(y,criteria),
            "source_veto":{"chatgpt":x["source_veto"],"claude":y["source_veto"],"blocked":veto,"reason":"At least one model vetoed or reported fewer than two independent reliable sources"},
            "independent_source_count":{"chatgpt":x["independent_source_count"],"claude":y["independent_source_count"]},
            "fact_status":{"chatgpt":x["fact_status"],"claude":y["fact_status"]},
            "criterion_gaps":gaps,
            "disagreement":any(g>=threshold for g in gaps.values()),
            "decision_status":"source_vetoed" if veto else "eligible_for_joint_deliberation"
        })
    return {"comparison_version":"1.2","rubric_status":"aligned","final_ranking_permitted":False,
    "final_top_three_selected":False,"preferred_top_three":{"chatgpt":chatgpt["preferred_top_three"],"claude":claude["preferred_top_three"]},
    "disagreement_gap_threshold":threshold,"min_independent_reliable_sources":min_independent_sources,"results":results,
    "mandatory_next_step":"ChatGPT and Claude must explicitly deliberate and agree on exactly three eligible topics. This comparison does not select topics or authorize production."}

def render_markdown(doc):
    lines=["# THE UNKNOWN FILES — Independent Model Choices and Comparison","","ChatGPT and Claude independently evaluated the exact same package. This report validates their evaluations and eligibility only; it does not select topics. Final selection requires explicit post-evaluation deliberation and confirmation by both models.","","ChatGPT top three: "+", ".join(doc["preferred_top_three"]["chatgpt"]),"Claude top three: "+", ".join(doc["preferred_top_three"]["claude"]),"",
    "| Topic ID | ChatGPT weighted avg | Claude weighted avg | ChatGPT veto | Claude veto | Disagreement | Status |",
    "|---|---:|---:|---|---|---|---|"]
    for r in doc["results"]:
        lines.append("| "+r["topic_id"]+" | "+str(r["chatgpt_diagnostic_average"])+" | "+str(r["claude_diagnostic_average"])+" | "+
        str(r["source_veto"]["chatgpt"])+" | "+str(r["source_veto"]["claude"])+" | "+str(r["disagreement"])+" | "+r["decision_status"]+" |")
    lines.extend(["","A veto from either model blocks a topic from consensus selection. At least two independent reliable sources are required regardless of an older package rubric.",""])
    return "\n".join(lines)

def build(package_path,chatgpt_path,claude_path,out_dir):
    package=load(package_path); a=load(chatgpt_path); b=load(claude_path)
    result=compare(package,a,b)
    out=Path(out_dir); out.mkdir(parents=True,exist_ok=True)
    (out/"model_comparison.json").write_text(json.dumps(result,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
    (out/"model_comparison.md").write_text(render_markdown(result),encoding="utf-8")
    print(f"Validated independent model evaluations: {len(result['results'])} topics")
    print("Eligible topics await explicit joint deliberation; no automatic production selection")
    return result

def main(argv=None):
    p=argparse.ArgumentParser()
    p.add_argument("--package",type=Path,default=Path("topic_selection/data/model_evaluations/evaluation_package.json"))
    p.add_argument("--chatgpt",type=Path,required=True)
    p.add_argument("--claude",type=Path,required=True)
    p.add_argument("--out",type=Path,default=Path("topic_selection/data/model_evaluations/comparison"))
    a=p.parse_args(argv); build(a.package,a.chatgpt,a.claude,a.out); return 0

if __name__=="__main__": raise SystemExit(main())

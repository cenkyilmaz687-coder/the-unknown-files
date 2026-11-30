from __future__ import annotations
import argparse, json
from datetime import datetime, timezone
from pathlib import Path

HERE=Path(__file__).resolve().parent
DEFAULT_TOPICS=HERE/"data"/"topics.json"
DEFAULT_CRITERIA=HERE/"scoring_criteria.json"
DEFAULT_OUT=HERE/"data"/"model_evaluations"
OUTPUTS={"chatgpt":"CHATGPT_EVALUATION_PROMPT.md","claude":"CLAUDE_EVALUATION_PROMPT.md"}

def read_json(path):
    with Path(path).open("r",encoding="utf-8") as f: return json.load(f)

def validate_inputs(topics_doc,criteria_doc):
    if not isinstance(topics_doc,dict) or topics_doc.get("schema_version")!="1.0": raise ValueError("topics.json schema_version 1.0 olmalı")
    topics=topics_doc.get("topics")
    if not isinstance(topics,list) or not topics: raise ValueError("Boş olmayan topics listesi gerekli")
    seen=set()
    for t in topics:
        if not isinstance(t,dict): raise ValueError("Her konu nesne olmalı")
        tid=t.get("id")
        if not isinstance(tid,str) or not tid.strip() or tid in seen: raise ValueError("Konu ID boş olamaz ve tekrarlanamaz")
        seen.add(tid)
        if not isinstance(t.get("title"),str) or not t["title"].strip(): raise ValueError(f"{tid}: title gerekli")
        if not isinstance(t.get("sources",[]),list): raise ValueError(f"{tid}: sources liste olmalı")
    if not isinstance(criteria_doc,dict) or criteria_doc.get("schema_version")!="1.0": raise ValueError("criteria schema_version 1.0 olmalı")
    criteria=criteria_doc.get("criteria")
    if not isinstance(criteria,dict) or not criteria: raise ValueError("Kriter listesi boş")
    total=0.0
    for key,item in criteria.items():
        if not isinstance(item,dict): raise ValueError(f"{key}: kriter nesnesi geçersiz")
        w=item.get("weight")
        if not isinstance(w,(int,float)) or isinstance(w,bool) or w<0: raise ValueError(f"{key}: ağırlık geçersiz")
        if item.get("direction") not in {"higher_is_better","lower_is_better"}: raise ValueError(f"{key}: direction geçersiz")
        total+=w
    if abs(total-1.0)>0.0001: raise ValueError("Kriter ağırlıklarının toplamı 1.0 olmalı")
    return topics,criteria

def rubric_notice(doc):
    keys=list(doc.get("criteria",{}))
    return (
        f"RUBRIC STATUS: NEEDS OWNER ALIGNMENT. Current repository has {len(keys)} weighted criteria ({', '.join(keys)}). "
        "The previously agreed project brief described a 7-part rubric: source verifiability 25%, hook 20%, Shorts fit 15%, visual potential 15%, originality 10%, bilingual fit 10%, risk 5%. "
        "These are not the same criterion keys or weights. Do not silently replace, merge, normalize, or reinterpret either rubric. "
        "Score every currently configured criterion individually and provide an unweighted diagnostic profile. Any weighted score is provisional and MUST NOT be used for final ranking until the owner resolves the rubric."
    )

def make_payload(topics,criteria_doc):
    cleaned=[]
    for t in topics:
        sources=[]
        for s in t.get("sources",[]):
            sources.append({"url":s.get("url",""),"publisher":s.get("publisher",""),"claim_supported":s.get("claim_supported",""),
            "link_check":s.get("link_check","unchecked"),"source_type":s.get("source_type","unclassified"),
            "editorial_status":"pending_unless_human_review_record_proves_otherwise"})
        cleaned.append({"id":t["id"],"title":t["title"],"summary":t.get("summary",""),"sources":sources})
    return {"package_version":"1.0","topics":cleaned,"criteria":criteria_doc,"rubric_status":"needs_owner_alignment","topic_count":len(cleaned),
    "generated_at":datetime.now(timezone.utc).isoformat(timespec="seconds")}

def render_prompt(model,payload):
    criteria=payload["criteria"]["criteria"]
    lines=[]
    for k,v in criteria.items():
        lines.append("- "+k+" | "+v.get("label_tr",k)+" | weight="+str(v["weight"])+" | direction="+v["direction"]+" | "+v.get("description",""))
    keys=", ".join(json.dumps(k,ensure_ascii=False)+': {"score": 1, "reason": "..."}' for k in criteria)
    return """# THE UNKNOWN FILES — """+model+""" Independent Topic Evaluation

You are an independent editorial research analyst, not the owner. You cannot approve sources, clear a veto, select final topics, or authorize publication.

## Mandatory rules
1. Evaluate every topic in evaluation_package.json; do not omit or invent candidates.
2. RSS records are discovery leads only, never evidence.
3. A link marked ok means reachable only; it does not prove publisher reliability, independence, or claim support.
4. Generic candidate descriptions are not proof that the page supports the claim.
5. Syndicated copies, same-publisher pages, and reports based on the same press release are not independent.
6. Do not invent sources, URLs, facts, audience metrics, or view counts. State evidence gaps.
7. Set source_veto=true unless at least one reliable independent source directly supports the core claim.
8. Separate verified facts, disputed interpretations, hypotheses, and unknowns.
9. Do not rank or select a final top three while rubric_status is needs_owner_alignment.
10. Return strict JSON only, with exactly one evaluation per topic and every configured criterion key.

## Rubric notice
"""+rubric_notice(payload["criteria"])+"""

## Configured criteria (1–5)
"""+ "\n".join(lines)+"""

For lower_is_better criteria, a higher raw score means MORE risk / worse outcome. Do not reverse raw scores.

## Additional assessments
- shorts_fit: 1–5 for a 45–60 second short; separate from weighted criteria.
- hook_strength, original_angle: concise text.
- fact_status: supported, partially_supported, disputed, or unverified.
- source_veto: boolean; source_veto_reason: explanation.
- independent_source_count: only substantiated independent, directly claim-supporting sources; use 0 if uncertain.
- source_notes: publisher, independence, direct support, limitations for each source.
- risk_notes: misinformation, legal, copyright, privacy, sensitivity, reputation.
- tr_short_adaptation and en_short_adaptation: cultural framing notes, not scripts.
- confidence: 1–5 plus confidence_reason.

## Required JSON shape
{
  "model": """+json.dumps(model.lower())+""",
  "package_version": "1.0",
  "rubric_status": "needs_owner_alignment",
  "evaluations": [{
    "topic_id": "exact topic ID",
    "scores": {"""+keys+"""},
    "shorts_fit": 1,
    "hook_strength": "...",
    "original_angle": "...",
    "fact_status": "unverified",
    "source_veto": true,
    "source_veto_reason": "...",
    "independent_source_count": 0,
    "source_notes": ["..."],
    "risk_notes": ["..."],
    "tr_short_adaptation": "...",
    "en_short_adaptation": "...",
    "confidence": 1,
    "confidence_reason": "..."
  }],
  "global_notes": ["..."],
  "recommended_follow_up_research": ["..."]
}

The complete shared candidate list and source records are in sibling file evaluation_package.json. Do not produce weighted final rankings or a final top three.
"""

def build(topics_path=DEFAULT_TOPICS,criteria_path=DEFAULT_CRITERIA,out_dir=DEFAULT_OUT):
    topics,criteria=validate_inputs(read_json(topics_path),read_json(criteria_path))
    payload=make_payload(topics,read_json(criteria_path))
    out_dir=Path(out_dir); out_dir.mkdir(parents=True,exist_ok=True)
    (out_dir/"evaluation_package.json").write_text(json.dumps(payload,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
    for model,name in OUTPUTS.items():
        (out_dir/name).write_text(render_prompt(model,payload),encoding="utf-8")
    print(f"Model evaluation packets generated: {len(topics)} topics")
    print("Rubric status: needs_owner_alignment; weighted ranking is provisional")
    return len(topics)

def main(argv=None):
    p=argparse.ArgumentParser()
    p.add_argument("--topics",type=Path,default=DEFAULT_TOPICS)
    p.add_argument("--criteria",type=Path,default=DEFAULT_CRITERIA)
    p.add_argument("--out",type=Path,default=DEFAULT_OUT)
    a=p.parse_args(argv); build(a.topics,a.criteria,a.out); return 0

if __name__=="__main__": raise SystemExit(main())

from __future__ import annotations
import argparse, json, hashlib
from datetime import datetime, timezone
from pathlib import Path

HERE=Path(__file__).resolve().parent
DEFAULT_TOPICS=HERE/"data"/"topics.json"
DEFAULT_CRITERIA=HERE/"scoring_criteria.json"
DEFAULT_OUT=HERE/"data"/"model_evaluations"
OUTPUTS={"chatgpt":"CHATGPT_EVALUATION_PROMPT.md","claude":"CLAUDE_EVALUATION_PROMPT.md"}
EXPECTED_WEIGHTS={
    "source_verifiability":0.25,"curiosity_hook":0.20,"shorts_fit":0.15,
    "visual_potential":0.15,"originality":0.10,"bilingual_fit":0.10,"risk":0.05
}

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
        if not isinstance(tid,str) or not tid.strip(): raise ValueError("Konu ID boş olamaz")
        tid=tid.strip()
        if tid in seen: raise ValueError("Konu ID tekrarlanamaz: "+tid)
        seen.add(tid)
        if not isinstance(t.get("title"),str) or not t["title"].strip(): raise ValueError(f"{tid}: title gerekli")
        if not isinstance(t.get("sources",[]),list): raise ValueError(f"{tid}: sources liste olmalı")
    if not isinstance(criteria_doc,dict) or criteria_doc.get("schema_version")!="1.0": raise ValueError("criteria schema_version 1.0 olmalı")
    criteria=criteria_doc.get("criteria")
    if not isinstance(criteria,dict) or set(criteria)!=set(EXPECTED_WEIGHTS): raise ValueError("Kriterler, kararlaştırılmış 7 kriterle birebir eşleşmeli")
    total=0.0
    for key,item in criteria.items():
        if not isinstance(item,dict): raise ValueError(f"{key}: kriter nesnesi geçersiz")
        w=item.get("weight")
        if not isinstance(w,(int,float)) or isinstance(w,bool) or abs(w-EXPECTED_WEIGHTS[key])>0.000001: raise ValueError(f"{key}: kararlaştırılmış ağırlık {EXPECTED_WEIGHTS[key]} olmalı")
        if item.get("direction") not in {"higher_is_better","lower_is_better"}: raise ValueError(f"{key}: direction geçersiz")
        total+=w
    if abs(total-1.0)>0.0001: raise ValueError("Kriter ağırlıklarının toplamı 1.0 olmalı")
    if criteria["risk"]["direction"]!="lower_is_better": raise ValueError("Risk kriteri lower_is_better olmalı")
    return topics,criteria

def rubric_notice(doc):
    return "RUBRIC STATUS: ALIGNED. The configured rubric exactly matches the owner's approved 7 criteria and weights: source 25%, hook 20%, Shorts fit 15%, visual potential 15%, originality 10%, bilingual fit 10%, risk 5%."

def package_fingerprint(payload):
    """Stable SHA-256 identity for the exact candidate list and rubric."""
    identity={key:payload[key] for key in ("package_version","topics","criteria","rubric_status","topic_count")}
    canonical=json.dumps(identity,ensure_ascii=False,sort_keys=True,separators=(",",":"))
    return hashlib.sha256(canonical.encode("utf-8")).hexdigest()

def make_payload(topics,criteria_doc):
    cleaned=[]
    for t in topics:
        sources=[]
        for s in t.get("sources",[]):
            sources.append({"url":s.get("url",""),"publisher":s.get("publisher",""),"claim_supported":s.get("claim_supported",""),
            "link_check":s.get("link_check","unchecked"),"source_type":s.get("source_type","unclassified"),
            "editorial_status":"pending_independent_model_evaluation"})
        cleaned.append({"id":t["id"].strip(),"title":t["title"].strip(),"summary":t.get("summary",""),"sources":sources})
    payload={"package_version":"1.0","topics":cleaned,"criteria":criteria_doc,"rubric_status":"aligned","topic_count":len(cleaned),
    "generated_at":datetime.now(timezone.utc).isoformat(timespec="seconds")}
    payload["package_hash"]=package_fingerprint(payload)
    return payload

def render_prompt(model,payload):
    criteria=payload["criteria"]["criteria"]
    lines=[]
    for k,v in criteria.items():
        lines.append("- "+k+" | "+v.get("label_tr",k)+" | weight="+str(v["weight"])+" | direction="+v["direction"]+" | "+v.get("description",""))
    keys=", ".join(json.dumps(k,ensure_ascii=False)+': {"score": 1, "reason": "..."}' for k in criteria)
    return """# THE UNKNOWN FILES — """+model+""" Independent Topic Evaluation

You are an independent editorial research analyst. Assess source reliability and direct claim support; set source_veto honestly. One reliable source directly supporting the core claim is sufficient; a second independent source is not required. You independently choose up to three eligible preferred topics. This is Phase A only; after both independent results exist, the models will conduct a separate explicit joint-deliberation phase.

## Strict access and action boundary
You MAY browse public web sources to open supplied URLs and independently verify claims, publisher reliability, source independence and relevant context. If a supplied source is weak, missing, broken or does not directly support the claim, search for a reliable primary source or other trustworthy reporting. Use only this evaluation_package.json, this prompt and public web sources. You MAY use the connected GitHub integration in read-only mode to retrieve ONLY these two exact files: topic_selection/manual_evaluations/evaluation_package.json and topic_selection/manual_evaluations/CLAUDE_EVALUATION_PROMPT.md. Do NOT list directories or inspect any other repository file, folder, workflow, issue, commit, branch, shortlist or the other model's evaluation. Do NOT edit, create, upload, delete, commit, push or modify any repository file. If either exact file cannot be retrieved, stop and report the missing file; do not request a ZIP upload. Return the requested JSON in your response only.

## Mandatory rules
1. Evaluate every topic in evaluation_package.json; do not omit or invent candidates.
2. RSS records are discovery leads only, never evidence.
3. Open supplied source URLs when accessible; link reachability alone is not claim verification.
4. Independently verify each core claim using reliable public sources. Prefer primary sources, peer-reviewed research, official records and direct institutional statements; use independent reporting for context.
5. Count only reliable source records that directly support the core claim. Syndicated copies, same-publisher pages and reports based on the same press release are not independent.
6. Do not invent sources, URLs, facts, audience metrics or view counts. State evidence gaps and include the exact source URLs you actually checked.
7. Set source_veto=true unless at least one reliable source directly supports the core claim. One source is sufficient; a second independent source is not required.
8. Separate verified facts, disputed interpretations, hypotheses and unknowns.
9. The seven configured criteria and weights are authoritative; score each criterion separately. For risk, 1 means low risk and 5 means high risk.
10. Return strict JSON only, with exactly one evaluation per topic and every configured criterion key.
11. The candidate count is dynamic; evaluate every topic in the package exactly once. Never assume 18 or another fixed count.
12. Copy package_hash exactly from evaluation_package.json; never calculate or invent it.
13. Independently rank your three best eligible topic IDs in preferred_top_three. If fewer than three qualify, return fewer; never pad. Every preference must pass source, factual-status and weighted-score eligibility rules. Do not see or infer the other model's choices.

## Rubric
"""+rubric_notice(payload["criteria"])+"""

## Configured criteria (1–5)
"""+ "\n".join(lines)+"""

For lower_is_better criteria, a higher raw score means MORE risk / worse outcome. Do not reverse raw scores.

## Additional fields
- source_veto: boolean; source_veto_reason: explanation.
- independent_source_count: count reliable source records that directly support the core claim; one is sufficient. Do not require a second independent source. Use 0 if no reliable direct support is established.
- fact_status: supported, partially_supported, disputed, or unverified.
- source_notes: publisher, independence, direct support, limitations for each source.
- risk_notes: misinformation, legal, copyright, privacy, sensitivity, reputation.
- tr_short_adaptation and en_short_adaptation: cultural framing notes, not scripts.
- confidence: 1–5 plus confidence_reason.

## Required JSON shape
{
  "package_hash": "COPY EXACT HASH FROM evaluation_package.json",
  "model": """+json.dumps(model.lower())+""",
  "package_version": "1.0",
  "rubric_status": "aligned",
  "preferred_top_three": ["up to 3 eligible topic IDs, ranked"],
  "evaluations": [{
    "topic_id": "exact topic ID",
    "scores": {"""+keys+"""},
    "source_veto": true,
    "source_veto_reason": "...",
    "independent_source_count": 0,
    "fact_status": "unverified",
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

The complete candidate list and source records are in evaluation_package.json. Independently rank your three best eligible topic IDs in preferred_top_three. Your independent top three is NOT the final decision. After both independent evaluations are complete, ChatGPT and Claude must review each other's results, discuss disagreements, and explicitly agree on exactly three eligible topic IDs. The final three are not determined by list intersection and may differ from either independent list, but every selected topic must pass both models' source, factual-status, weighted-score and disagreement gates. If explicit agreement on exactly three eligible topics is not reached, production remains blocked. GitHub only validates a separately recorded joint_consensus.json and never chooses, fills or substitutes topics. The project owner chooses which completed video to publish.
"""

def build(topics_path=DEFAULT_TOPICS,criteria_path=DEFAULT_CRITERIA,out_dir=DEFAULT_OUT):
    topics,criteria=validate_inputs(read_json(topics_path),read_json(criteria_path))
    payload=make_payload(topics,read_json(criteria_path))
    out_dir=Path(out_dir); out_dir.mkdir(parents=True,exist_ok=True)
    (out_dir/"evaluation_package.json").write_text(json.dumps(payload,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
    for model,name in OUTPUTS.items():
        (out_dir/name).write_text(render_prompt(model,payload),encoding="utf-8")
    print(f"Model evaluation packets generated: {len(topics)} topics")
    print("Rubric status: aligned to approved 7 criteria; independent model assessment enabled; final selection requires explicit joint deliberation")
    return len(topics)

def main(argv=None):
    p=argparse.ArgumentParser()
    p.add_argument("--topics",type=Path,default=DEFAULT_TOPICS)
    p.add_argument("--criteria",type=Path,default=DEFAULT_CRITERIA)
    p.add_argument("--out",type=Path,default=DEFAULT_OUT)
    a=p.parse_args(argv); build(a.topics,a.criteria,a.out); return 0

if __name__=="__main__": raise SystemExit(main())

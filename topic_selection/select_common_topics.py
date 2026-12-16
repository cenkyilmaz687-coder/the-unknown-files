from __future__ import annotations
import argparse, json
from pathlib import Path
import compare_evaluations as comparison

BLOCKED_FACT_STATUSES = {"disputed", "unverified"}

def select_common(package: dict, chatgpt: dict, claude: dict) -> dict:
    """Validate independent evaluations and prepare a discussion brief; never select a final trio."""
    compared = comparison.compare(package, chatgpt, claude)
    rules = package.get("criteria", {}).get("selection", {})
    minimum_score = rules.get("min_eligible_weighted_score", 3.5)
    eligible, deferred = [], []
    for row in compared["results"]:
        reasons = []
        veto, counts, facts = row["source_veto"], row["independent_source_count"], row["fact_status"]
        a, b = row["chatgpt_diagnostic_average"], row["claude_diagnostic_average"]
        if veto["blocked"]: reasons.append("En az bir model kaynak vetosu verdi veya iki bağımsız güvenilir kaynak eşiği sağlanmadı.")
        if a < minimum_score: reasons.append(f"ChatGPT puanı eşik altında: {a} < {minimum_score}.")
        if b < minimum_score: reasons.append(f"Claude puanı eşik altında: {b} < {minimum_score}.")
        if row["disagreement"]: reasons.append("En az bir kriterde puan farkı anlaşmazlık eşiğine ulaştı.")
        if facts["chatgpt"] in BLOCKED_FACT_STATUSES or facts["claude"] in BLOCKED_FACT_STATUSES:
            reasons.append("Modellerden en az biri temel olguları disputed/unverified olarak işaretledi.")
        item = {"topic_id":row["topic_id"],"title":row["title"],"chatgpt_score":a,"claude_score":b,
                "source_veto":veto,"independent_source_count":counts,"fact_status":facts,
                "criterion_gaps":row["criterion_gaps"],"disagreement":row["disagreement"]}
        if reasons: item["exclusion_reasons"]=reasons; deferred.append(item)
        else: eligible.append(item)
    return {
        "selection_version":"2.0","package_hash":package["package_hash"],"rubric_status":"aligned",
        "selection_status":"awaiting_joint_deliberation","automatic_selection_permitted":False,
        "final_top_three_selected":False,"selected_topics":[],
        "independent_top_three":{"chatgpt":chatgpt["preferred_top_three"],"claude":claude["preferred_top_three"]},
        "eligible_topics":eligible,"deferred_topics":deferred,
        "counts":{"evaluated":len(compared["results"]),"eligible":len(eligible),"deferred":len(deferred)},
        "mandatory_next_step":"ChatGPT and Claude must review the comparison, discuss differences, and explicitly agree on exactly three eligible topic IDs. Save both confirmations and the discussion record in joint_consensus.json. No intersection-based auto-selection is permitted."
    }

def render_markdown(doc):
    lines=["# THE UNKNOWN FILES — Joint deliberation brief","","**Status: awaiting_joint_deliberation**","","This report validates independent evaluations only. It does not select topics and does not infer agreement from list overlap.","",
    "ChatGPT independent top three: "+", ".join(doc["independent_top_three"]["chatgpt"]),
    "Claude independent top three: "+", ".join(doc["independent_top_three"]["claude"]),"",
    "| Topic ID | Title | ChatGPT score | Claude score | Eligibility |","|---|---|---:|---:|---|"]
    eligible={x["topic_id"] for x in doc["eligible_topics"]}
    for x in doc["eligible_topics"]+doc["deferred_topics"]:
        lines.append(f"| {x['topic_id']} | {x['title']} | {x['chatgpt_score']} | {x['claude_score']} | {'eligible for discussion' if x['topic_id'] in eligible else 'blocked'} |")
    lines.extend(["","**Next:** explicit discussion and agreement by both models on exactly three eligible IDs. If agreement is not reached, production remains blocked.",""])
    return "\n".join(lines)

def build(package_path,chatgpt_path,claude_path,out_dir):
    package=json.loads(Path(package_path).read_text(encoding="utf-8"))
    chatgpt=json.loads(Path(chatgpt_path).read_text(encoding="utf-8"))
    claude=json.loads(Path(claude_path).read_text(encoding="utf-8"))
    result=select_common(package,chatgpt,claude); out=Path(out_dir); out.mkdir(parents=True,exist_ok=True)
    (out/"discussion_brief.json").write_text(json.dumps(result,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
    (out/"discussion_brief.md").write_text(render_markdown(result)+"\n",encoding="utf-8")
    print(f"Validated {result['counts']['evaluated']} evaluations; awaiting explicit joint deliberation.")
    return result

def main(argv=None):
    p=argparse.ArgumentParser()
    p.add_argument("--package",type=Path,required=True);p.add_argument("--chatgpt",type=Path,required=True)
    p.add_argument("--claude",type=Path,required=True);p.add_argument("--out",type=Path,default=Path("topic_selection/manual_evaluations/comparison"))
    a=p.parse_args(argv);build(a.package,a.chatgpt,a.claude,a.out);return 0
if __name__=="__main__":raise SystemExit(main())

from __future__ import annotations
import argparse, json
from pathlib import Path
import compare_evaluations as comparison

BLOCKED_FACT_STATUSES = {"disputed", "unverified"}

def select_common(package: dict, chatgpt: dict, claude: dict) -> dict:
    """Accept only the exact three-topic overlap of the two independent model lists."""
    compared = comparison.compare(package, chatgpt, claude)
    rules = package.get("criteria", {}).get("selection", {})
    minimum_score = rules.get("min_eligible_weighted_score", 3.5)
    top_n = rules.get("final_selection_n", 3)
    if not isinstance(minimum_score, (int, float)) or isinstance(minimum_score, bool):
        raise ValueError("min_eligible_weighted_score geçersiz")
    if not isinstance(top_n, int) or isinstance(top_n, bool) or top_n != 3:
        raise ValueError("Bu proje için final_selection_n tam olarak 3 olmalı")
    eligible, deferred = [], []
    for row in compared["results"]:
        reasons = []
        veto, counts, facts = row["source_veto"], row["independent_source_count"], row["fact_status"]
        a, b = row["chatgpt_diagnostic_average"], row["claude_diagnostic_average"]
        if veto["blocked"]: reasons.append("En az bir model kaynak vetosu verdi veya güvenilir kaynak sayısı sıfır.")
        if a < minimum_score: reasons.append(f"ChatGPT puanı eşik altında: {a} < {minimum_score}.")
        if b < minimum_score: reasons.append(f"Claude puanı eşik altında: {b} < {minimum_score}.")
        if row["disagreement"]: reasons.append("En az bir kriterde iki model arasındaki puan farkı anlaşmazlık eşiğine ulaştı.")
        if facts["chatgpt"] in BLOCKED_FACT_STATUSES or facts["claude"] in BLOCKED_FACT_STATUSES:
            reasons.append("Modellerden en az biri temel olguları disputed/unverified olarak işaretledi.")
        if counts["chatgpt"] < 1 or counts["claude"] < 1:
            reasons.append("Her iki modelde de en az bir güvenilir kaynak doğrulanamadı.")
        item = {
            "topic_id": row["topic_id"], "title": row["title"],
            "chatgpt_score": a, "claude_score": b, "consensus_score": round((a+b)/2, 3),
            "source_veto": veto, "independent_source_count": counts, "fact_status": facts,
            "criterion_gaps": row["criterion_gaps"], "disagreement": row["disagreement"],
            "caveat": "En az bir model fact_status=partially_supported verdi; senaryo dili bu sınıra uymalı."
                if "partially_supported" in (facts["chatgpt"], facts["claude"]) else None,
        }
        if reasons: item["exclusion_reasons"] = reasons; deferred.append(item)
        else: eligible.append(item)
    eligible_by_id = {x["topic_id"]: x for x in eligible}
    chatgpt_choices = compared["preferred_top_three"]["chatgpt"]
    claude_choices = compared["preferred_top_three"]["claude"]
    shared = [tid for tid in chatgpt_choices if tid in set(claude_choices)]
    shared_eligible = [tid for tid in shared if tid in eligible_by_id]
    confirmed = len(shared) == 3 and len(shared_eligible) == 3
    selected = [eligible_by_id[tid] for tid in shared_eligible] if confirmed else []
    selected_ids = {x["topic_id"] for x in selected}
    status = "consensus_confirmed" if confirmed else "consensus_incomplete"
    return {
        "selection_version": "1.1", "package_hash": package["package_hash"],
        "rubric_status": "aligned", "selection_status": status,
        "automatic_selection_permitted": confirmed, "final_top_three_selected": confirmed,
        "selection_rule": {
            "top_n": 3, "minimum_score_per_model": minimum_score,
            "both_models_must_pass_source_veto": True, "minimum_reliable_sources_per_model": 1,
            "material_disagreement_blocks_automatic_selection": True,
            "blocked_fact_statuses": sorted(BLOCKED_FACT_STATUSES),
            "ranking": "Exactly the three IDs independently preferred by both models; GitHub validates and never fills or replaces a choice.",
            "chatgpt_independent_top_three": chatgpt_choices, "claude_independent_top_three": claude_choices,
            "shared_choices": shared, "shared_eligible_choices": shared_eligible,
            "fallback_or_padding_permitted": False,
        },
        "selected_topics": selected,
        "eligible_but_not_mutually_selected": [x for x in eligible if x["topic_id"] not in selected_ids],
        "deferred_topics": deferred,
        "counts": {"evaluated": len(compared["results"]), "eligible": len(eligible),
                   "selected": len(selected), "shared": len(shared), "deferred": len(deferred)},
        "decision_note": "Üç konu iki modelin bağımsız ilk üç listesinde ortak olduğu için doğrulandı."
            if confirmed else "Üç ortak ve uygun tercih oluşmadı. GitHub eksik seçimleri doldurmaz; yeniden değerlendirme gerekir.",
        "owner_role": "ChatGPT and Claude jointly decide the three topics through the exact overlap of their independent top-three lists. GitHub only validates. The project owner chooses which completed videos to publish.",
    }

def render_markdown(doc: dict) -> str:
    lines = ["# THE UNKNOWN FILES — Ortak Konu Seçimi", "",
             f"Durum: **{doc['selection_status']}**", "", doc["decision_note"], "",
             "| Sıra | Konu | ChatGPT | Claude | Ortak puan |", "|---:|---|---:|---:|---:|"]
    for i, item in enumerate(doc["selected_topics"], 1):
        lines.append(f"| {i} | {item['title']} ({item['topic_id']}) | {item['chatgpt_score']:.3f} | {item['claude_score']:.3f} | **{item['consensus_score']:.3f}** |")
    if not doc["selected_topics"]:
        lines.append("| — | Üçlü ortak karar oluşmadı; konu seçilmedi | — | — | — |")
    lines.extend(["", "## Ortak seçilmeyen uygun konular", ""])
    for item in doc["eligible_but_not_mutually_selected"]:
        lines.append(f"- **{item['topic_id']} — {item['title']}**: İki modelin ilk üç ortak tercihi değil.")
    lines.extend(["", "## Vetolu veya uygun bulunmayan konular", ""])
    for item in doc["deferred_topics"]:
        lines.append(f"- **{item['topic_id']} — {item['title']}**")
        for reason in item["exclusion_reasons"]: lines.append(f"  - {reason}")
    lines.extend(["", "Yalnızca iki modelin aynı üç topic_id üzerinde ortaklaşması seçim oluşturur. Puan sıralaması eksik ortak tercihi tamamlayamaz. GitHub karar vermez.", ""])
    return "\n".join(lines)

def build(package_path: Path, chatgpt_path: Path, claude_path: Path, out_dir: Path) -> dict:
    package = json.loads(package_path.read_text(encoding="utf-8"))
    chatgpt = json.loads(chatgpt_path.read_text(encoding="utf-8"))
    claude = json.loads(claude_path.read_text(encoding="utf-8"))
    result = select_common(package, chatgpt, claude)
    out_dir.mkdir(parents=True, exist_ok=True)
    (out_dir/"common_selection.json").write_text(json.dumps(result, ensure_ascii=False, indent=2)+"\n", encoding="utf-8")
    (out_dir/"common_selection.md").write_text(render_markdown(result)+"\n", encoding="utf-8")
    print(f"Consensus: {result['counts']['selected']} selected / {result['counts']['evaluated']} evaluated ({result['selection_status']})")
    return result

def main(argv=None) -> int:
    p=argparse.ArgumentParser(description="Validate the exact three-topic overlap selected independently by ChatGPT and Claude.")
    p.add_argument("--package", type=Path, required=True)
    p.add_argument("--chatgpt", type=Path, required=True)
    p.add_argument("--claude", type=Path, required=True)
    p.add_argument("--out", type=Path, default=Path("topic_selection/data/model_evaluations/common_selection"))
    a=p.parse_args(argv); build(a.package, a.chatgpt, a.claude, a.out); return 0

if __name__ == "__main__": raise SystemExit(main())

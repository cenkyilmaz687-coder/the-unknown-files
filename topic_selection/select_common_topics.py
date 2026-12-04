from __future__ import annotations

import argparse
import json
from pathlib import Path

import compare_evaluations as comparison

BLOCKED_FACT_STATUSES = {"disputed", "unverified"}


def select_common(package: dict, chatgpt: dict, claude: dict) -> dict:
    """Prioritize shared model preferences, then fill by mean score from jointly eligible topics."""
    compared = comparison.compare(package, chatgpt, claude)
    rules = package.get("criteria", {}).get("selection", {})
    minimum_score = rules.get("min_eligible_weighted_score", 3.5)
    top_n = rules.get("final_selection_n", 3)

    if not isinstance(minimum_score, (int, float)) or isinstance(minimum_score, bool):
        raise ValueError("min_eligible_weighted_score geçersiz")
    if not isinstance(top_n, int) or isinstance(top_n, bool) or top_n < 1:
        raise ValueError("final_selection_n pozitif tam sayı olmalı")

    eligible = []
    deferred = []

    for row in compared["results"]:
        reasons = []
        veto = row["source_veto"]
        counts = row["independent_source_count"]
        facts = row["fact_status"]
        chatgpt_score = row["chatgpt_diagnostic_average"]
        claude_score = row["claude_diagnostic_average"]

        if veto["blocked"]:
            reasons.append("En az bir model kaynak vetosu verdi veya güvenilir kaynak sayısı sıfır.")
        if chatgpt_score < minimum_score:
            reasons.append(f"ChatGPT puanı eşik altında: {chatgpt_score} < {minimum_score}.")
        if claude_score < minimum_score:
            reasons.append(f"Claude puanı eşik altında: {claude_score} < {minimum_score}.")
        if row["disagreement"]:
            reasons.append("En az bir kriterde iki model arasındaki puan farkı anlaşmazlık eşiğine ulaştı.")
        if facts["chatgpt"] in BLOCKED_FACT_STATUSES or facts["claude"] in BLOCKED_FACT_STATUSES:
            reasons.append("Modellerden en az biri temel olguları disputed/unverified olarak işaretledi.")
        if counts["chatgpt"] < 1 or counts["claude"] < 1:
            reasons.append("Her iki modelde de en az bir güvenilir kaynak doğrulanamadı.")

        item = {
            "topic_id": row["topic_id"],
            "title": row["title"],
            "chatgpt_score": chatgpt_score,
            "claude_score": claude_score,
            "consensus_score": round((chatgpt_score + claude_score) / 2, 3),
            "source_veto": veto,
            "independent_source_count": counts,
            "fact_status": facts,
            "criterion_gaps": row["criterion_gaps"],
            "disagreement": row["disagreement"],
            "caveat": (
                "En az bir model fact_status=partially_supported verdi; senaryo dili bu sınıra uymalı."
                if "partially_supported" in (facts["chatgpt"], facts["claude"])
                else None
            ),
        }

        if reasons:
            item["exclusion_reasons"] = reasons
            deferred.append(item)
        else:
            eligible.append(item)

    eligible.sort(key=lambda item: (-item["consensus_score"], item["topic_id"]))
    eligible_by_id = {item["topic_id"]: item for item in eligible}
    chatgpt_choices = compared["preferred_top_three"]["chatgpt"]
    claude_choices = compared["preferred_top_three"]["claude"]
    shared = [topic_id for topic_id in chatgpt_choices if topic_id in set(claude_choices)]
    selected_ids = [topic_id for topic_id in shared if topic_id in eligible_by_id]
    for item in eligible:
        if len(selected_ids) >= top_n:
            break
        if item["topic_id"] not in selected_ids:
            selected_ids.append(item["topic_id"])
    selected = [eligible_by_id[topic_id] for topic_id in selected_ids]
    not_selected = [item for item in eligible if item["topic_id"] not in selected_ids]

    if len(selected) == top_n:
        status = "top_three_selected"
    elif selected:
        status = "fewer_than_three_eligible"
    else:
        status = "no_eligible_topics"

    return {
        "selection_version": "1.0",
        "package_hash": package["package_hash"],
        "rubric_status": "aligned",
        "selection_status": status,
        "automatic_selection_permitted": True,
        "final_top_three_selected": len(selected) == top_n,
        "selection_rule": {
            "top_n": top_n,
            "minimum_score_per_model": minimum_score,
            "both_models_must_pass_source_veto": True,
            "minimum_reliable_sources_per_model": 1,
            "material_disagreement_blocks_automatic_selection": True,
            "blocked_fact_statuses": sorted(BLOCKED_FACT_STATUSES),
            "ranking": "Prioritize topics independently selected by both models; fill remaining places by mean of both weighted scores; ties broken by topic_id.",
            "chatgpt_independent_top_three": chatgpt_choices,
            "claude_independent_top_three": claude_choices,
            "shared_first_choices": shared,
        },
        "selected_topics": selected,
        "eligible_but_below_cutoff": not_selected,
        "deferred_topics": deferred,
        "counts": {
            "evaluated": len(compared["results"]),
            "eligible": len(eligible),
            "selected": len(selected),
            "deferred": len(deferred),
        },
        "owner_role": "ChatGPT and Claude each independently selected three topics. Shared selections are prioritized; remaining places use the mean of both models weighted scores after all veto and eligibility checks. The project owner reviews completed videos and chooses which to publish.",
    }


def render_markdown(doc: dict) -> str:
    lines = [
        "# THE UNKNOWN FILES — Ortak Konu Seçimi",
        "",
        f"Durum: **{doc['selection_status']}**",
        "",
        "| Sıra | Konu | ChatGPT | Claude | Ortak puan |",
        "|---:|---|---:|---:|---:|",
    ]
    for index, item in enumerate(doc["selected_topics"], 1):
        lines.append(
            f"| {index} | {item['title']} ({item['topic_id']}) | "
            f"{item['chatgpt_score']:.3f} | {item['claude_score']:.3f} | "
            f"**{item['consensus_score']:.3f}** |"
        )
    if not doc["selected_topics"]:
        lines.append("| — | Otomatik seçime uygun konu yok | — | — | — |")

    lines.extend(["", "## Otomatik seçime alınmayanlar", ""])
    for item in doc["deferred_topics"]:
        lines.append(f"- **{item['topic_id']} — {item['title']}**")
        for reason in item["exclusion_reasons"]:
            lines.append(f"  - {reason}")
    for item in doc["eligible_but_below_cutoff"]:
        lines.append(
            f"- **{item['topic_id']} — {item['title']}**: "
            "Uygun ancak ilk sıralamaya giremedi."
        )
    lines.extend([
        "",
        "Seçim yalnızca aynı package_hash ile doğrulanmış iki model JSON'una dayanır. "
        "Herhangi bir veto, sıfır güvenilir kaynak, düşük puan, ciddi kriter anlaşmazlığı "
        "veya disputed/unverified olgu durumu otomatik seçimi engeller.",
        "",
    ])
    return "\n".join(lines)


def build(package_path: Path, chatgpt_path: Path, claude_path: Path, out_dir: Path) -> dict:
    package = json.loads(package_path.read_text(encoding="utf-8"))
    chatgpt = json.loads(chatgpt_path.read_text(encoding="utf-8"))
    claude = json.loads(claude_path.read_text(encoding="utf-8"))
    result = select_common(package, chatgpt, claude)
    out_dir.mkdir(parents=True, exist_ok=True)
    (out_dir / "common_selection.json").write_text(
        json.dumps(result, ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8",
    )
    (out_dir / "common_selection.md").write_text(
        render_markdown(result) + "\n",
        encoding="utf-8",
    )
    print(
        f"Common selection: {result['counts']['selected']} selected / "
        f"{result['counts']['evaluated']} evaluated "
        f"({result['selection_status']})"
    )
    return result


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(
        description="ChatGPT and Claude evaluations: validate agreement and select common top three."
    )
    parser.add_argument("--package", type=Path, required=True)
    parser.add_argument("--chatgpt", type=Path, required=True)
    parser.add_argument("--claude", type=Path, required=True)
    parser.add_argument("--out", type=Path, default=Path("topic_selection/data/model_evaluations/common_selection"))
    args = parser.parse_args(argv)
    build(args.package, args.chatgpt, args.claude, args.out)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

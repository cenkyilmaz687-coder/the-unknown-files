from __future__ import annotations

import argparse
import json
import re
from pathlib import Path


def read_json(path: Path) -> dict:
    return json.loads(path.read_text(encoding="utf-8"))


def safe_id(value: str) -> str:
    if not isinstance(value, str) or not re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9._-]{0,63}", value):
        raise ValueError(f"Unsafe topic ID: {value!r}")
    return value


def build_queue(package: dict, chatgpt: dict, claude: dict, selection: dict) -> dict:
    """Queue only after explicit post-discussion confirmation by both models."""
    expected_hash=package.get("package_hash")
    if not expected_hash or chatgpt.get("package_hash")!=expected_hash or claude.get("package_hash")!=expected_hash:
        raise ValueError("All model files must match the exact evaluation package hash")
    if selection.get("package_hash")!=expected_hash: raise ValueError("Joint consensus does not match evaluation package")
    if selection.get("schema_version")!="1.0" or selection.get("decision_method")!="explicit_joint_deliberation":
        raise ValueError("A schema 1.0 explicit_joint_deliberation record is required")
    if selection.get("selection_status")!="consensus_confirmed" or selection.get("final_top_three_selected") is not True:
        raise ValueError("Production requires explicit confirmed joint consensus")
    confirmations=selection.get("confirmations")
    if not isinstance(confirmations,dict) or confirmations.get("chatgpt") is not True or confirmations.get("claude") is not True:
        raise ValueError("Both ChatGPT and Claude must explicitly confirm the final decision")
    discussion=selection.get("joint_discussion")
    if not isinstance(discussion,dict) or not isinstance(discussion.get("summary"),str) or len(discussion["summary"].strip())<30:
        raise ValueError("A substantive joint discussion summary is required")
    if not isinstance(discussion.get("resolved_objections"),list): raise ValueError("resolved_objections list is required")
    selected=selection.get("selected_topics")
    if not isinstance(selected,list) or len(selected)!=3: raise ValueError("Exactly three jointly agreed topics are required")
    selected_ids=[safe_id(row.get("topic_id")) for row in selected if isinstance(row,dict)]
    if len(selected_ids)!=3 or len(set(selected_ids))!=3: raise ValueError("Exactly three unique topic IDs are required")
    topic_map={row["id"]:row for row in package.get("topics",[])}
    eval_maps={}
    for name,doc in (("chatgpt",chatgpt),("claude",claude)):
        rows=doc.get("evaluations")
        if not isinstance(rows,list): raise ValueError(f"{name} evaluations missing")
        eval_maps[name]={row.get("topic_id"):row for row in rows if isinstance(row,dict)}
    criteria=package.get("criteria",{}).get("criteria",{})
    rules=package.get("criteria",{}).get("selection",{})
    minimum_score=rules.get("min_eligible_weighted_score",3.5); gap_threshold=rules.get("disagreement_gap_threshold",2)
    queue=[]
    for row in selected:
        tid=safe_id(row.get("topic_id")); topic=topic_map.get(tid)
        if topic is None: raise ValueError(f"Selected topic not in package: {tid}")
        if not isinstance(row.get("rationale"),str) or len(row["rationale"].strip())<20: raise ValueError(f"{tid}: joint rationale required")
        if not isinstance(row.get("objections_resolved"),list): raise ValueError(f"{tid}: objections_resolved list required")
        models={name:values.get(tid) for name,values in eval_maps.items()}
        if any(value is None for value in models.values()): raise ValueError(f"Missing model evaluation for {tid}")
        for name,value in models.items():
            if value.get("source_veto") is not False or value.get("independent_source_count",0)<1: raise ValueError(f"{name} source veto or no reliable direct source for {tid}")
            if value.get("fact_status") in {"disputed","unverified"}: raise ValueError(f"{name} fact status blocks {tid}")
            total=sum((6-item["score"] if criteria[key]["direction"]=="lower_is_better" else item["score"])*criteria[key]["weight"] for key,item in value["scores"].items())
            if total<minimum_score: raise ValueError(f"{name} weighted score below threshold for {tid}")
        gaps={key:abs(models["chatgpt"]["scores"][key]["score"]-models["claude"]["scores"][key]["score"]) for key in criteria}
        if any(gap>=gap_threshold for gap in gaps.values()): raise ValueError(f"Unresolved material score disagreement blocks {tid}")
        queue.append({"topic_id":tid,"title":topic.get("title",""),"summary":topic.get("summary",""),"sources":topic.get("sources",[]),
          "joint_decision":row,"model_evaluations":models,"source_review_status":"pending_direct_source_verification","owner_topic_approval":"not_required",
          "direct_source_verification_required_before_scripting":True,
          "production_status":"awaiting_direct_source_verification"})
    return {"schema_version":"1.0","package_hash":expected_hash,"selection_status":"consensus_confirmed",
      "decision_method":"explicit_joint_deliberation","joint_discussion":discussion,"confirmations":confirmations,
      "selected_count":len(queue),"topics":queue}


def render_prompt(topic: dict) -> str:
    sources = json.dumps(topic["sources"], ensure_ascii=False, indent=2)
    topic_id = topic["topic_id"]
    special_checks = {
        "t92b658": """- Wallaby: describe human transport as the researchers' strong inference, not absolute proof of the exact transport method.
- The “fresh meat” purpose is a hypothesis only; do not state it as established fact.
- Attribute “earliest evidence” to the researchers/study and explain what the archaeological evidence actually establishes.
- Directly open the Science paper DOI https://doi.org/10.1126/science.aeh5214 before scripting.""",
        "t4ff6b5": """- Hera/DART: this was a controlled planetary-defence impact experiment; Dimorphos was not destroyed and the system was not on a collision course with Earth.
- The origin of observed boulders remains an open question; use neutral wording and do not call them an “attack”.
- Attribute “stadium-sized” to ESA as an approximate comparison, not a measured exact diameter.
- Directly open ESA's mission report https://www.esa.int/articles/about-us/directorates/operations/space-safety/hera/hera-reveals-stadium-sized-asteroid-crater-left-after-spacecraft-impact and the JAXA project report https://hera.isas.jaxa.jp/wp-hera/en/5117/ before scripting.""",
        "t4a109e": """- JWST little red dot: preserve candidate/possible language. Do not state that the object is a confirmed black hole or call “baby black hole” an established fact.
- Clearly distinguish the 2025 candidate publication from the 2026 spectroscopic confirmation reported by the University of Tokyo.
- Directly open the University of Tokyo release https://www.s.u-tokyo.ac.jp/en/press/11294/ and follow its link to the underlying peer-reviewed paper before scripting."""
    }.get(topic_id, "- No topic-specific exception; verify every claim directly against its cited source.")
    opinions = json.dumps(topic["model_evaluations"], ensure_ascii=False, indent=2)
    return f"""# THE UNKNOWN FILES — Bilingual Shorts Draft Brief

Topic: {topic['title']}
Topic ID: {topic['topic_id']}

## Release gates
This topic passed the two-model consensus gate. Prepare complete Turkish and English videos for owner review. The owner does not approve topics or sources separately; the owner chooses after watching completed videos. Do not present unverified details as facts.

## Mandatory topic-specific factual guardrails
{special_checks}

## Research material supplied
Summary: {topic.get('summary') or 'No summary supplied.'}

Source candidates (candidate status is not approval; open each relevant source and verify direct claim support before scripting):
{sources}

Independent model evaluations (opinions, not source approvals):
{opinions}

## Required production output
Create two original, audience-adapted 45–60 second Shorts scripts:
1. Turkish narration, natural spoken Turkish.
2. English narration, natural global-English adaptation, not literal translation.

For each language provide:
- Title
- A compelling first-two-second hook
- Full narration with approximate timestamps
- A closing question
- Sentence-by-sentence source mapping using at least one reliable source that directly supports each important factual claim
- A clear distinction between established facts, disputed interpretations, hypotheses and unknowns

Then provide:
- 6–8 scene storyboard with 9:16 visual descriptions
- On-screen text per scene
- Image-generation prompts for original visuals; never depict fabricated evidence as real
- Separate subtitle text for Turkish and English
- Pronunciation notes and target voice direction
- A claim-to-source verification table

Do not invent dates, numbers, quotations, names, causes, eyewitness details, or URLs. One reliable, directly relevant source is sufficient; a second independent source is not mandatory. If a reliable source does not support a detail, omit it or label it uncertain. Do not use copyrighted footage or music without documented commercial rights.
"""


def build_files(package_path: Path, chatgpt_path: Path, claude_path: Path, selection_path: Path, out_dir: Path) -> dict:
    package, chatgpt, claude, selection = map(read_json, (package_path, chatgpt_path, claude_path, selection_path))
    queue = build_queue(package, chatgpt, claude, selection)
    out_dir.mkdir(parents=True, exist_ok=True)
    (out_dir / "production_queue.json").write_text(json.dumps(queue, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    for topic in queue["topics"]:
        folder = out_dir / safe_id(topic["topic_id"])
        folder.mkdir(parents=True, exist_ok=True)
        (folder / "RESEARCH_AND_SCRIPT_PROMPT.md").write_text(render_prompt(topic), encoding="utf-8")
        (folder / "SOURCE_NOTES.json").write_text(json.dumps({
            "topic_id": topic["topic_id"],
            "status": "pending_direct_source_verification",
            "human_editor_approval_required": False,
            "direct_source_verification_required_before_scripting": True,
            "owner_topic_approval": "not_required",
            "sources": topic["sources"]
        }, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        (folder / "VIDEO_ASSET_PLAN.md").write_text(
            "# Video asset plan\n\n"
            "- [ ] Primary/peer-reviewed sources opened and directly checked before scripting\n"
            "- [ ] Important claims matched to at least one reliable source\n"
            "- [ ] Turkish and English scripts completed\n"
            "- [ ] 6–8 original/licensed 9:16 visuals created and source/licence logged\n"
            "- [ ] Turkish voiceover recorded/generated with commercial rights documented\n"
            "- [ ] English voiceover recorded/generated with commercial rights documented\n"
            "- [ ] Turkish SRT captions synchronized\n"
            "- [ ] English SRT captions synchronized\n"
            "- [ ] Render manifest validated\n"
            "- [ ] Completed Turkish and English videos delivered to owner for selection\n"
            "- [ ] Owner selects which videos to publish\n"
            "- [ ] Manual YouTube upload\n",
            encoding="utf-8"
        )
    return queue


def main(argv=None):
    parser = argparse.ArgumentParser(description="Prepare a source-gated bilingual Shorts production queue after model consensus.")
    parser.add_argument("--package", type=Path, required=True)
    parser.add_argument("--chatgpt", type=Path, required=True)
    parser.add_argument("--claude", type=Path, required=True)
    parser.add_argument("--selection", type=Path, required=True)
    parser.add_argument("--out", type=Path, required=True)
    args = parser.parse_args(argv)
    queue = build_files(args.package, args.chatgpt, args.claude, args.selection, args.out)
    print(f"Production queue prepared: {queue['selected_count']} topics; proceed to bilingual video production and owner video selection.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

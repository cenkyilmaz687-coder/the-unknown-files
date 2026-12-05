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
    """Queue eligible consensus topics; one reliable source per key claim is enough."""
    expected_hash = package.get("package_hash")
    if not expected_hash or chatgpt.get("package_hash") != expected_hash or claude.get("package_hash") != expected_hash:
        raise ValueError("All model files must match the exact evaluation package hash")
    if selection.get("package_hash") != expected_hash:
        raise ValueError("Consensus selection does not match evaluation package")
    selected = selection.get("selected_topics")
    if selection.get("selection_status") != "consensus_confirmed" or selection.get("final_top_three_selected") is not True:
        raise ValueError("Production queue requires a confirmed exact three-topic ChatGPT+Claude consensus")
    if not isinstance(selected, list) or len(selected) != 3:
        raise ValueError("Exactly three mutually selected topics are required; fallback and padding are forbidden")
    chatgpt_choices, claude_choices = chatgpt.get("preferred_top_three"), claude.get("preferred_top_three")
    if not isinstance(chatgpt_choices, list) or not isinstance(claude_choices, list):
        raise ValueError("Both independent preferred_top_three lists are required")
    shared = [tid for tid in chatgpt_choices if tid in set(claude_choices)]
    selected_ids = [row.get("topic_id") for row in selected if isinstance(row, dict)]
    if len(shared) != 3 or len(selected_ids) != 3 or set(selected_ids) != set(shared):
        raise ValueError("Production queue must contain exactly the three shared model choices; GitHub cannot fill or replace topics")
    topic_map = {row["id"]: row for row in package.get("topics", [])}
    eval_maps = {}
    for name, doc in (("chatgpt", chatgpt), ("claude", claude)):
        rows = doc.get("evaluations")
        if not isinstance(rows, list):
            raise ValueError(f"{name} evaluations missing")
        eval_maps[name] = {row.get("topic_id"): row for row in rows if isinstance(row, dict)}
    queue = []
    for row in selected:
        tid = safe_id(row.get("topic_id"))
        topic = topic_map.get(tid)
        if topic is None:
            raise ValueError(f"Selected topic not in package: {tid}")
        models = {name: values.get(tid) for name, values in eval_maps.items()}
        if any(value is None for value in models.values()):
            raise ValueError(f"Missing model evaluation for {tid}")
        if any(value.get("source_veto") is not False or value.get("independent_source_count", 0) < 1 for value in models.values()):
            raise ValueError(f"Source veto or no substantiated reliable source for {tid}")
        queue.append({
            "topic_id": tid,
            "title": topic.get("title", ""),
            "summary": topic.get("summary", ""),
            "sources": topic.get("sources", []),
            "consensus": row,
            "model_evaluations": models,
            "source_review_status": "ai_checked",
            "owner_topic_approval": "not_required",
            "production_status": "ready_for_bilingual_video_production"
        })
    return {
        "schema_version": "1.0",
        "package_hash": expected_hash,
        "selection_status": selection.get("selection_status"),
        "selected_count": len(queue),
        "topics": queue
    }


def render_prompt(topic: dict) -> str:
    sources = json.dumps(topic["sources"], ensure_ascii=False, indent=2)
    opinions = json.dumps(topic["model_evaluations"], ensure_ascii=False, indent=2)
    return f"""# THE UNKNOWN FILES — Bilingual Shorts Draft Brief

Topic: {topic['title']}
Topic ID: {topic['topic_id']}

## Release gates
This topic passed the two-model consensus gate. Prepare complete Turkish and English videos for owner review. The owner does not approve topics or sources separately; the owner chooses after watching completed videos. Do not present unverified details as facts.

## Research material supplied
Summary: {topic.get('summary') or 'No summary supplied.'}

Source candidates (candidate status is not approval):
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
            "status": "ai_checked",
            "human_editor_approval_required": False,
            "owner_topic_approval": "not_required",
            "sources": topic["sources"]
        }, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        (folder / "VIDEO_ASSET_PLAN.md").write_text(
            "# Video asset plan\n\n"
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

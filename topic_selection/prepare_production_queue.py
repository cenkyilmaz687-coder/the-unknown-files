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
    expected_hash = package.get("package_hash")
    if not expected_hash or chatgpt.get("package_hash") != expected_hash or claude.get("package_hash") != expected_hash:
        raise ValueError("All model files must match the exact evaluation package hash")
    if selection.get("package_hash") != expected_hash:
        raise ValueError("Consensus selection does not match evaluation package")
    selected = selection.get("selected_topics")
    if not isinstance(selected, list):
        raise ValueError("selected_topics must be a list")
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
            raise ValueError(f"Source veto or insufficient independent sources for {tid}")
        queue.append({
            "topic_id": tid,
            "title": topic.get("title", ""),
            "summary": topic.get("summary", ""),
            "sources": topic.get("sources", []),
            "consensus": row,
            "model_evaluations": models,
            "source_review_status": "pending_human_editor_review",
            "owner_topic_approval": False,
            "production_status": "draft_prompt_ready_source_review_and_owner_approval_required"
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
This is a research and script-drafting brief only. Human source review and project-owner topic approval are still pending. Do not present unverified details as facts. Do not render or publish.

## Research material supplied
Summary: {topic.get('summary') or 'No summary supplied.'}

Source candidates (candidate status is not approval):
{sources}

Independent model evaluations (opinions, not source approvals):
{opinions}

## Required next output after source review
Create two original, audience-adapted 45–60 second Shorts scripts:
1. Turkish narration, natural spoken Turkish.
2. English narration, natural global-English adaptation, not literal translation.

For each language provide:
- Title
- A compelling first-two-second hook
- Full narration with approximate timestamps
- A closing question
- Sentence-by-sentence source mapping using only sources that a human editor has approved
- A clear distinction between established facts, disputed interpretations, hypotheses and unknowns

Then provide:
- 6–8 scene storyboard with 9:16 visual descriptions
- On-screen text per scene
- Image-generation prompts for original visuals; never depict fabricated evidence as real
- Separate subtitle text for Turkish and English
- Pronunciation notes and target voice direction
- A claim-to-source verification table

Do not invent dates, numbers, quotations, names, causes, eyewitness details, or URLs. If the approved sources do not support a detail, omit it or label it uncertain. Do not use copyrighted footage or music without documented commercial rights.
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
        (folder / "SOURCE_REVIEW_REQUIRED.json").write_text(json.dumps({
            "topic_id": topic["topic_id"],
            "status": "pending",
            "human_editor_approval_required": True,
            "owner_topic_approval": False,
            "sources": topic["sources"]
        }, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        (folder / "VIDEO_ASSET_PLAN.md").write_text(
            "# Video asset plan\n\n"
            "- [ ] Human source review completed\n"
            "- [ ] Owner topic approval recorded\n"
            "- [ ] 6–8 original/licensed 9:16 visuals created and source/licence logged\n"
            "- [ ] Turkish voiceover recorded/generated with commercial rights documented\n"
            "- [ ] English voiceover recorded/generated with commercial rights documented\n"
            "- [ ] Turkish SRT captions synchronized\n"
            "- [ ] English SRT captions synchronized\n"
            "- [ ] Render manifest validated\n"
            "- [ ] Owner final video approval recorded\n"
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
    print(f"Production queue prepared: {queue['selected_count']} topics; source review and owner approval remain mandatory.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

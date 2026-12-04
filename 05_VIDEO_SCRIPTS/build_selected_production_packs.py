from __future__ import annotations

import argparse
import json
import re
from pathlib import Path

from build_production_pack import ProductionPackError, build_pack


class QueueBuildError(ValueError):
    pass


def load_json(path: Path) -> dict:
    try:
        value = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        raise QueueBuildError(f"Could not read {path}: {exc}") from exc
    if not isinstance(value, dict):
        raise QueueBuildError(f"{path} must contain a JSON object")
    return value


def build_selected(queue_path: Path, brief_dir: Path, output_dir: Path) -> list[Path]:
    queue = load_json(queue_path)
    topics = queue.get("topics")
    if not isinstance(topics, list):
        raise QueueBuildError("Production queue must contain a topics list")
    selected_ids = set()
    for row in topics:
        if not isinstance(row, dict):
            raise QueueBuildError("Every production queue topic must be an object")
        topic_id = row.get("topic_id")
        if not isinstance(topic_id, str) or not re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9._-]{0,63}", topic_id):
            raise QueueBuildError(f"Unsafe or missing selected topic_id: {topic_id!r}")
        if topic_id in selected_ids:
            raise QueueBuildError(f"Duplicate topic in production queue: {topic_id}")
        selected_ids.add(topic_id)

    if not brief_dir.is_dir():
        return []
    outputs = []
    seen = set()
    for brief_path in sorted(brief_dir.glob("*.json")):
        brief = load_json(brief_path)
        topic_id = brief.get("topic_id")
        if not isinstance(topic_id, str) or brief_path.stem != topic_id:
            raise QueueBuildError(f"Brief filename must match its topic_id: {brief_path.name}")
        if topic_id not in selected_ids:
            raise QueueBuildError(f"Brief topic is not in the current two-model consensus queue: {topic_id}")
        if topic_id in seen:
            raise QueueBuildError(f"Duplicate production brief: {topic_id}")
        seen.add(topic_id)
        try:
            outputs.append(build_pack(brief_path, output_dir))
        except ProductionPackError as exc:
            raise QueueBuildError(f"{topic_id}: {exc}") from exc
    return outputs


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description="Build bilingual production packs only for two-model consensus topics")
    parser.add_argument("--queue", type=Path, required=True)
    parser.add_argument("--brief-dir", type=Path, default=Path("05_VIDEO_SCRIPTS/production_briefs"))
    parser.add_argument("--out", type=Path, default=Path("05_VIDEO_SCRIPTS/production_output"))
    args = parser.parse_args(argv)
    try:
        outputs = build_selected(args.queue, args.brief_dir, args.out)
    except QueueBuildError as exc:
        parser.exit(1, f"Production pack build blocked: {exc}\n")
    if not outputs:
        print("No production brief found for the current consensus queue; no video pack was generated.")
    else:
        for output in outputs:
            print(f"Bilingual production pack created: {output}")
    print("This step creates scripts and production assets plans; actual audio, licensed visuals and MP4 rendering are separate steps.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

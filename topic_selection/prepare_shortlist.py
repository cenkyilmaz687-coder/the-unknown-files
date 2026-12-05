from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
DEFAULT_TOPICS = HERE / "data" / "topics.json"
DEFAULT_OUT = HERE / "data" / "shortlisting"


def read_json(path: Path) -> dict:
    return json.loads(path.read_text(encoding="utf-8"))


def fingerprint(payload: dict) -> str:
    identity = {
        "pool_version": payload["pool_version"],
        "topics": payload["topics"],
        "topic_count": payload["topic_count"],
    }
    canonical = json.dumps(
        identity, ensure_ascii=False, sort_keys=True, separators=(",", ":")
    )
    return hashlib.sha256(canonical.encode("utf-8")).hexdigest()


def build(topics_path: Path = DEFAULT_TOPICS, out_dir: Path = DEFAULT_OUT) -> dict:
    source = read_json(topics_path)
    if source.get("schema_version") != "1.0":
        raise ValueError("topics.json schema_version 1.0 olmalı")
    raw_topics = source.get("topics")
    if not isinstance(raw_topics, list) or not raw_topics:
        raise ValueError("Aday havuzu boş olmayan topics listesi içermeli")

    topics = []
    seen = set()
    for item in raw_topics:
        if not isinstance(item, dict):
            raise ValueError("Aday konu nesnesi geçersiz")
        topic_id = item.get("id")
        title = item.get("title")
        if not isinstance(topic_id, str) or not topic_id.strip():
            raise ValueError("Aday konu ID boş olamaz")
        if topic_id in seen:
            raise ValueError(f"Tekrarlanan konu ID: {topic_id}")
        if not isinstance(title, str) or not title.strip():
            raise ValueError(f"{topic_id}: title gerekli")
        seen.add(topic_id)
        sources = item.get("sources", [])
        if not isinstance(sources, list):
            raise ValueError(f"{topic_id}: sources liste olmalı")
        topics.append({
            "id": topic_id.strip(),
            "title": title.strip(),
            "summary": item.get("summary", ""),
            "sources": sources,
        })

    payload = {
        "pool_version": "1.0",
        "topics": topics,
        "topic_count": len(topics),
    }
    payload["pool_hash"] = fingerprint(payload)

    out_dir.mkdir(parents=True, exist_ok=True)
    (out_dir / "candidate_pool.json").write_text(
        json.dumps(payload, ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8",
    )

    prompt = f"""# THE UNKNOWN FILES — ChatGPT First-Pass Shortlist

Review every candidate in the attached candidate_pool.json and select exactly 10 topics for the independent ChatGPT + Claude evaluation stage.

Rules:
- Select exactly 10 genuinely suitable topics. Do not lower quality to reach the count. If fewer than 10 qualify, do not pad; return selection_status=insufficient_eligible_topics and the pipeline will stop before Claude evaluation. If exactly 10 qualify, return selection_status=ready.
- There is NO recency requirement. Historical events, ancient civilizations, and old discoveries are allowed.
- One reliable independent source directly supporting the core claim is sufficient; two sources are not mandatory.
- RSS records are discovery leads only. A reachable link does not prove claim support or source independence.
- Exclude duplicate/repetitive topics, unsupported claims, and topics with no credible independent source.
- Prefer clear 45–60 second Shorts stories with strong hooks, visual potential, originality, and natural Turkish/English adaptation.
- Do not invent sources, claims, or URLs.
- Preserve the exact topic IDs from the pool.

Return strict JSON only:
{{
  "pool_hash": "{payload['pool_hash']}",
  "model": "chatgpt",
  "selection_status": "ready or insufficient_eligible_topics",
  "selected_topic_ids": ["topic_id_1"],
  "selection_reasons": [
    {{"topic_id": "topic_id_1", "reason": "Why this topic qualifies"}}
  ],
  "excluded_topic_ids": ["topic_id_2"],
  "notes": ["Important evidence gaps or caveats"]
}}

Every selected ID must appear exactly once in selection_reasons. Every excluded ID must be a real pool ID and must not also be selected. The complete candidate pool is in candidate_pool.json. Do not perform the seven-criterion final evaluation yet; this is only the exact-10 shortlist stage.
"""
    (out_dir / "CHATGPT_SHORTLIST_PROMPT.md").write_text(prompt, encoding="utf-8")
    print(f"Shortlist packet generated: {len(topics)} candidates; exactly 10 topics are required before Claude evaluation.")
    return payload


def main(argv=None) -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--topics", type=Path, default=DEFAULT_TOPICS)
    parser.add_argument("--out", type=Path, default=DEFAULT_OUT)
    args = parser.parse_args(argv)
    build(args.topics, args.out)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

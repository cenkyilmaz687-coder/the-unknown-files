from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path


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


def apply(pool: dict, shortlist: dict) -> dict:
    if not isinstance(pool, dict) or pool.get("pool_version") != "1.0":
        raise ValueError("candidate_pool.json sürümü geçersiz")
    topics = pool.get("topics")
    if not isinstance(topics, list) or len(topics) < 10:
        raise ValueError("Ham aday havuzunda 10 konu seçilebilecek kadar aday bulunmalı")
    if pool.get("topic_count") != len(topics):
        raise ValueError("topic_count gerçek aday sayısıyla eşleşmiyor")
    expected_hash = fingerprint(pool)
    if pool.get("pool_hash") != expected_hash:
        raise ValueError("candidate_pool.json pool_hash doğrulaması başarısız")
    if not isinstance(shortlist, dict) or shortlist.get("model") != "chatgpt":
        raise ValueError("shortlist model değeri chatgpt olmalı")
    if shortlist.get("pool_hash") != expected_hash:
        raise ValueError("ChatGPT shortlist farklı aday havuzuna ait")
    ids = shortlist.get("selected_topic_ids")
    if not isinstance(ids, list):
        raise ValueError("selected_topic_ids liste olmalı")
    if shortlist.get("selection_status") != "ready":
        raise ValueError("10 uygun konu bulunamadı; Claude değerlendirme paketi oluşturulamaz")
    if len(ids) != 10:
        raise ValueError("selected_topic_ids tam olarak 10 konu içermeli")
    if any(not isinstance(topic_id, str) for topic_id in ids):
        raise ValueError("selected_topic_ids yalnızca metin ID içermeli")
    if len(set(ids)) != len(ids):
        raise ValueError("selected_topic_ids içinde tekrar eden ID var")
    topic_map = {item["id"]: item for item in topics}
    unknown = [topic_id for topic_id in ids if topic_id not in topic_map]
    if unknown:
        raise ValueError("Bilinmeyen topic_id: " + ", ".join(map(str, unknown)))
    reasons = shortlist.get("selection_reasons")
    if not isinstance(reasons, list):
        raise ValueError("selection_reasons liste olmalı")
    reason_map = {}
    for row in reasons:
        if not isinstance(row, dict):
            raise ValueError("selection_reasons kaydı geçersiz")
        topic_id = row.get("topic_id")
        reason = row.get("reason")
        if topic_id in reason_map:
            raise ValueError(f"Tekrarlanan selection reason: {topic_id}")
        if not isinstance(reason, str) or not reason.strip():
            raise ValueError(f"{topic_id}: seçim gerekçesi gerekli")
        reason_map[topic_id] = reason.strip()
    if set(reason_map) != set(ids):
        raise ValueError("Her seçilen konu için tam bir gerekçe gerekli")
    excluded = shortlist.get("excluded_topic_ids", [])
    if not isinstance(excluded, list) or len(set(excluded)) != len(excluded):
        raise ValueError("excluded_topic_ids liste olmalı ve tekrar içermemeli")
    if any(topic_id not in topic_map for topic_id in excluded):
        raise ValueError("excluded_topic_ids bilinmeyen konu içeriyor")
    if set(ids) & set(excluded):
        raise ValueError("Bir konu hem seçilmiş hem elenmiş olamaz")
    selected_topics = [topic_map[topic_id] for topic_id in ids]
    return {
        "schema_version": "1.0",
        "topics": selected_topics,
        "shortlist_metadata": {
            "pool_hash": expected_hash,
            "model": "chatgpt",
            "selected_count": len(selected_topics),
            "required_count": 10,
            "selection_reasons": [
                {"topic_id": topic_id, "reason": reason_map[topic_id]}
                for topic_id in ids
            ],
            "notes": shortlist.get("notes", []),
        },
    }


def main(argv=None) -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--pool", type=Path, required=True)
    parser.add_argument("--shortlist", type=Path, required=True)
    parser.add_argument("--out", type=Path, required=True)
    args = parser.parse_args(argv)
    pool = json.loads(args.pool.read_text(encoding="utf-8"))
    shortlist = json.loads(args.shortlist.read_text(encoding="utf-8"))
    result = apply(pool, shortlist)
    if not result["topics"]:
        raise ValueError("ChatGPT hiçbir konu seçmedi; değerlendirme paketi oluşturulmadı")
    args.out.parent.mkdir(parents=True, exist_ok=True)
    args.out.write_text(
        json.dumps(result, ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8",
    )
    print(f"ChatGPT shortlist validated: {len(result['topics'])} topics (maximum 10).")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

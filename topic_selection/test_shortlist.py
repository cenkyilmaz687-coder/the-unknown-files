import apply_shortlist as ap
import prepare_shortlist as ps


def pool_fixture(count=12):
    topics = [
        {"id": f"T{i+1}", "title": f"Topic {i+1}", "summary": "summary", "sources": []}
        for i in range(count)
    ]
    payload = {"pool_version": "1.0", "topics": topics, "topic_count": count}
    payload["pool_hash"] = ps.fingerprint(payload)
    return payload


def shortlist_fixture(pool, count=10):
    ids = [item["id"] for item in pool["topics"][:count]]
    return {
        "pool_hash": pool["pool_hash"],
        "model": "chatgpt",
        "selection_status": "ready" if count == 10 else "insufficient_eligible_topics",
        "selected_topic_ids": ids,
        "selection_reasons": [
            {"topic_id": topic_id, "reason": "Clear hook and evidence candidate."}
            for topic_id in ids
        ],
        "excluded_topic_ids": [item["id"] for item in pool["topics"][count:]],
        "notes": [],
    }


def test_valid_shortlist_requires_exactly_ten():
    pool = pool_fixture(15)
    result = ap.apply(pool, shortlist_fixture(pool, 10))
    assert len(result["topics"]) == 10


def test_shortlist_with_fewer_than_ten_is_rejected():
    pool = pool_fixture(12)
    try:
        ap.apply(pool, shortlist_fixture(pool, 7))
    except ValueError as exc:
        assert "10 uygun konu" in str(exc)
    else:
        raise AssertionError("fewer than 10 topics must stop the pipeline")


def test_more_than_ten_is_rejected():
    pool = pool_fixture(15)
    shortlist = shortlist_fixture(pool, 10)
    shortlist["selected_topic_ids"].append("T11")
    shortlist["selection_reasons"].append({"topic_id": "T11", "reason": "extra"})
    try:
        ap.apply(pool, shortlist)
    except ValueError as exc:
        assert "tam olarak 10" in str(exc)
    else:
        raise AssertionError("more than 10 topics must fail")


def test_wrong_pool_hash_is_rejected():
    pool = pool_fixture(12)
    shortlist = shortlist_fixture(pool, 10)
    shortlist["pool_hash"] = "0" * 64
    try:
        ap.apply(pool, shortlist)
    except ValueError as exc:
        assert "farklı aday havuzu" in str(exc)
    else:
        raise AssertionError("wrong pool hash must fail")


def test_unknown_and_duplicate_ids_are_rejected():
    pool = pool_fixture(12)
    shortlist = shortlist_fixture(pool, 10)
    shortlist["selected_topic_ids"][0] = "UNKNOWN"
    try:
        ap.apply(pool, shortlist)
    except ValueError as exc:
        assert "Bilinmeyen topic_id" in str(exc)
    else:
        raise AssertionError("unknown ID must fail")

    shortlist = shortlist_fixture(pool, 10)
    shortlist["selected_topic_ids"][1] = shortlist["selected_topic_ids"][0]
    try:
        ap.apply(pool, shortlist)
    except ValueError as exc:
        assert "tekrar eden ID" in str(exc)
    else:
        raise AssertionError("duplicate ID must fail")


def test_every_selected_topic_needs_exactly_one_reason():
    pool = pool_fixture(12)
    shortlist = shortlist_fixture(pool, 10)
    shortlist["selection_reasons"].pop()
    try:
        ap.apply(pool, shortlist)
    except ValueError as exc:
        assert "tam bir gerekçe" in str(exc)
    else:
        raise AssertionError("missing reason must fail")

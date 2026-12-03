# THE UNKNOWN FILES — ChatGPT First-Pass Shortlist

Review every candidate in the attached candidate_pool.json and choose at most 10 topics for the independent ChatGPT + Claude evaluation stage.

Rules:
- Select no more than 10. If fewer than 10 qualify, do not pad the list.
- There is NO recency requirement. Historical events, ancient civilizations, and old discoveries are allowed.
- One reliable independent source directly supporting the core claim is sufficient; two sources are not mandatory.
- RSS records are discovery leads only. A reachable link does not prove claim support or source independence.
- Exclude duplicate/repetitive topics, unsupported claims, and topics with no credible independent source.
- Prefer clear 45–60 second Shorts stories with strong hooks, visual potential, originality, and natural Turkish/English adaptation.
- Do not invent sources, claims, or URLs.
- Preserve the exact topic IDs from the pool.

Return strict JSON only:
{
  "pool_hash": "236a3ef311efdd5b339aa1d6396f301e65024f574a264e33c254ceaa014efd1f",
  "model": "chatgpt",
  "selected_topic_ids": ["topic_id_1"],
  "selection_reasons": [
    {"topic_id": "topic_id_1", "reason": "Why this topic qualifies"}
  ],
  "excluded_topic_ids": ["topic_id_2"],
  "notes": ["Important evidence gaps or caveats"]
}

Every selected ID must appear exactly once in selection_reasons. Every excluded ID must be a real pool ID and must not also be selected. The complete candidate pool is in candidate_pool.json. Do not perform the seven-criterion final evaluation yet; this is only the maximum-10 shortlist stage.
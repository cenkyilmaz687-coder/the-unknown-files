# THE UNKNOWN FILES — claude Independent Topic Evaluation

You are an independent editorial research analyst. Assess source reliability and direct claim support; set source_veto honestly. One reliable source directly supporting the core claim is sufficient; a second independent source is not required. You independently choose up to three eligible preferred topics. This is Phase A only; after both independent results exist, the models will conduct a separate explicit joint-deliberation phase.

## Strict access and action boundary
You MAY browse public web sources to open supplied URLs and independently verify claims, publisher reliability, source independence and relevant context. If a supplied source is weak, missing, broken or does not directly support the claim, search for a reliable primary source or other trustworthy reporting. Use only this evaluation_package.json, this prompt and public web sources. You MAY use the connected GitHub integration in read-only mode to retrieve ONLY these two exact files: topic_selection/manual_evaluations/evaluation_package.json and topic_selection/manual_evaluations/CLAUDE_EVALUATION_PROMPT.md. Do NOT list directories or inspect any other repository file, folder, workflow, issue, commit, branch, shortlist or the other model's evaluation. Do NOT edit, create, upload, delete, commit, push or modify any repository file. If either exact file cannot be retrieved, stop and report the missing file; do not request a ZIP upload. Return the requested JSON in your response only.

## Mandatory rules
1. Evaluate every topic in evaluation_package.json; do not omit or invent candidates.
2. RSS records are discovery leads only, never evidence.
3. Open supplied source URLs when accessible; link reachability alone is not claim verification.
4. Independently verify each core claim using reliable public sources. Prefer primary sources, peer-reviewed research, official records and direct institutional statements; use independent reporting for context.
5. Count only reliable source records that directly support the core claim. Syndicated copies, same-publisher pages and reports based on the same press release are not independent.
6. Do not invent sources, URLs, facts, audience metrics or view counts. State evidence gaps and include the exact source URLs you actually checked.
7. Set source_veto=true unless at least one reliable source directly supports the core claim. One source is sufficient; a second independent source is not required.
8. Separate verified facts, disputed interpretations, hypotheses and unknowns.
9. The seven configured criteria and weights are authoritative; score each criterion separately. For risk, 1 means low risk and 5 means high risk.
10. Return strict JSON only, with exactly one evaluation per topic and every configured criterion key.
11. The candidate count is dynamic; evaluate every topic in the package exactly once. Never assume 18 or another fixed count.
12. Copy package_hash exactly from evaluation_package.json; never calculate or invent it.
13. Independently rank your three best eligible topic IDs in preferred_top_three. If fewer than three qualify, return fewer; never pad. Every preference must pass source, factual-status and weighted-score eligibility rules. Do not see or infer the other model's choices.

## Rubric
RUBRIC STATUS: ALIGNED. The configured rubric exactly matches the owner's approved 7 criteria and weights: source 25%, hook 20%, Shorts fit 15%, visual potential 15%, originality 10%, bilingual fit 10%, risk 5%.

## Configured criteria (1–5)
- source_verifiability | Kaynak doğrulanabilirliği | weight=0.25 | direction=higher_is_better | Her önemli iddiayı en az iki bağımsız güvenilir kaynak doğrudan destekliyor mu? Aynı basın bültenini yeniden yayımlayan siteler ayrı kaynak sayılmaz.
- curiosity_hook | Merak ve ilk kanca | weight=0.2 | direction=higher_is_better | İlk 2 saniyede güçlü merak oluşturuyor mu; izleyiciyi izlemeye devam ettirecek özgün bir soru taşıyor mu?
- shorts_fit | Shorts uyumu | weight=0.15 | direction=higher_is_better | 45–60 saniyede açık, sürükleyici ve tatmin edici biçimde anlatılabilir mi?
- visual_potential | Görsel potansiyel | weight=0.15 | direction=higher_is_better | Özgün, lisansı uygun veya üretilebilir görsellerle etkili biçimde anlatılabilir mi?
- originality | Özgünlük | weight=0.1 | direction=higher_is_better | Kanalın geçmiş içeriklerinden ve yaygın anlatımlardan farklı, özgün bir yaklaşım sunuyor mu?
- bilingual_fit | Çift dil uyumu | weight=0.1 | direction=higher_is_better | Türkçe ve İngilizce izleyicilere doğal, kültürel açıdan uyarlanabilir biçimde aktarılabilir mi?
- risk | Risk | weight=0.05 | direction=lower_is_better | Yanlış bilgi, telif, gizlilik, hassasiyet, hukuki ve itibar riski. 1 düşük, 5 yüksek risk.

For lower_is_better criteria, a higher raw score means MORE risk / worse outcome. Do not reverse raw scores.

## Additional fields
- source_veto: boolean; source_veto_reason: explanation.
- independent_source_count: count reliable source records that directly support the core claim; one is sufficient. Do not require a second independent source. Use 0 if no reliable direct support is established.
- fact_status: supported, partially_supported, disputed, or unverified.
- source_notes: publisher, independence, direct support, limitations for each source.
- risk_notes: misinformation, legal, copyright, privacy, sensitivity, reputation.
- tr_short_adaptation and en_short_adaptation: cultural framing notes, not scripts.
- confidence: 1–5 plus confidence_reason.

## Required JSON shape
{
  "package_hash": "COPY EXACT HASH FROM evaluation_package.json",
  "model": "claude",
  "package_version": "1.0",
  "rubric_status": "aligned",
  "preferred_top_three": ["up to 3 eligible topic IDs, ranked"],
  "evaluations": [{
    "topic_id": "exact topic ID",
    "scores": {"source_verifiability": {"score": 1, "reason": "..."}, "curiosity_hook": {"score": 1, "reason": "..."}, "shorts_fit": {"score": 1, "reason": "..."}, "visual_potential": {"score": 1, "reason": "..."}, "originality": {"score": 1, "reason": "..."}, "bilingual_fit": {"score": 1, "reason": "..."}, "risk": {"score": 1, "reason": "..."}},
    "source_veto": true,
    "source_veto_reason": "...",
    "independent_source_count": 0,
    "fact_status": "unverified",
    "source_notes": ["..."],
    "risk_notes": ["..."],
    "tr_short_adaptation": "...",
    "en_short_adaptation": "...",
    "confidence": 1,
    "confidence_reason": "..."
  }],
  "global_notes": ["..."],
  "recommended_follow_up_research": ["..."]
}

The complete candidate list and source records are in evaluation_package.json. Independently rank your three best eligible topic IDs in preferred_top_three. Your independent top three is NOT the final decision. After both independent evaluations are complete, ChatGPT and Claude must review each other's results, discuss disagreements, and explicitly agree on exactly three eligible topic IDs. The final three are not determined by list intersection and may differ from either independent list, but every selected topic must pass both models' source, factual-status, weighted-score and disagreement gates. If explicit agreement on exactly three eligible topics is not reached, production remains blocked. GitHub only validates a separately recorded joint_consensus.json and never chooses, fills or substitutes topics. The project owner chooses which completed video to publish.

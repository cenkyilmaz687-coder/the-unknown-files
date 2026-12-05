# THE UNKNOWN FILES - Topic Selection

This folder contains candidate screening, independent model evaluation, and strict three-topic consensus validation.

## Agreed decision flow

1. Discovery creates the candidate pool. ChatGPT reviews it and selects at most 10 topics. Fewer than 10 are allowed; never pad the list.
2. The exact selected shortlist and scoring rubric are frozen into one evaluation package with a package hash.
3. ChatGPT and Claude receive the exact same package and independently research and evaluate every topic. Neither model sees the other's evaluation or preferences before submitting.
4. ChatGPT independently ranks its preferred three eligible topics. Claude independently ranks its preferred three eligible topics.
5. Final selection is permitted only when the exact same three topic IDs appear in both models' top-three lists and all source, factual-status, score and disagreement gates pass.
6. If fewer than three eligible topics overlap, the result is `consensus_incomplete`, no topics are selected, and no production queue is created. GitHub never fills missing places using scores or its own ranking.
7. The project owner reviews completed videos and chooses which to publish. YouTube upload remains manual.

## Claude scope

Claude is an independent evaluator only. Its handoff contains only:
- `evaluation_package.json`
- `CLAUDE_EVALUATION_PROMPT.md`

Claude may browse public web sources to verify claims and inspect supplied URLs. Claude must not access the GitHub repository, other project folders, private files or the other model's evaluation. Claude must not edit, create, commit or push repository files. It returns strict JSON in its response; save that response as `claude_evaluation.json`.

## Technical integrity

- A stable pool hash binds the discovery pool; a package hash binds the exact shortlisted topics and rubric.
- Both model evaluations must carry the exact same package hash.
- Every package topic must have exactly one evaluation.
- Each model must return up to three ranked eligible preferred topic IDs; no ineligible topic may be preferred.
- Missing, extra, duplicate, unknown or mismatched records are rejected.
- RSS and link reachability are discovery/check signals, not proof of claim support.
- At least one reliable source directly supporting the core claim is required; a second independent source is not mandatory.
- The minimum weighted score is 3.5; risk is reverse-oriented for weighted scoring.
- A two-point or greater difference on any criterion blocks that topic.
- The exact shared top three are the only permitted final choices. No score-based fallback or padding is allowed.
- GitHub validates model decisions; it does not make the editorial decision.

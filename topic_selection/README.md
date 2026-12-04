# THE UNKNOWN FILES - Topic Selection

This folder contains candidate screening, independent model evaluation, and consensus selection.

## Agreed decision flow

1. Discovery creates the candidate pool. ChatGPT reviews it and selects at most 10 topics. Fewer than 10 are allowed; never pad the list.
2. The exact selected shortlist (up to 10 topics) is frozen into one evaluation package with a package hash.
3. ChatGPT and Claude receive the exact same package and evaluate all topics independently. Neither model sees the other's preferences before submitting.
4. ChatGPT independently names its preferred top three. Claude independently names its preferred top three. Each choice must pass its own source and eligibility checks.
5. The consensus selector prioritizes topics present in both independent top-three lists. If fewer than three overlap, it fills remaining places from candidates that pass both models' eligibility checks, ranked by the mean of both weighted scores. Any source veto, lack of a reliable source directly supporting a key claim, blocked fact status, or material score disagreement excludes a candidate.
6. If fewer than three topics qualify, the system returns fewer than three. It never pads.
7. The project owner chooses which completed video to publish.

## Claude scope

Claude is an independent evaluator only. Its handoff contains only:
- `evaluation_package.json`
- `CLAUDE_EVALUATION_PROMPT.md`

Claude returns `claude_evaluation.json` in its response. It must not inspect, edit, create, commit, or push any other project file. Do not grant it a broader working role. The handoff files are the only material it needs for this task.

## Technical integrity

- A stable pool hash binds the exact discovery pool; a package hash binds the exact shortlisted topics and rubric.
- Both model evaluations must carry the exact same package hash.
- Every package topic must have exactly one evaluation.
- Each model must provide up to three distinct preferred topic IDs, matching the number of eligible topics (never padding).
- Missing, extra, duplicate, unknown, or mismatched records are rejected.
- RSS and link reachability are discovery/check signals, not proof of claim support.
- At least one reliable source directly supporting a key claim is required; a second independent source is not mandatory.
- The minimum eligible weighted score is 3.5; risk is reverse-oriented.
- The final selection is based on both models, not a ChatGPT-only decision.

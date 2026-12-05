# THE UNKNOWN FILES - Topic Selection

This folder contains candidate screening, independent model evaluation, and strict three-topic consensus validation.

## Agreed decision flow

1. Discovery collects a dynamic raw candidate pool. GitHub does not choose the final shortlist.
2. ChatGPT reviews the complete raw pool and selects exactly 10 topics for THE UNKNOWN FILES. If fewer than 10 genuinely qualify, it does not pad; the cycle stops before Claude evaluation.
3. The exact 10-topic shortlist and approved scoring rubric are frozen into one evaluation package with a package hash. The package contains no ChatGPT scores, ranking, reasons, or preferred choices.
4. ChatGPT and Claude independently research and evaluate every topic in the exact same package. Neither model sees the other's evaluation before submitting.
5. Each model independently ranks up to three eligible preferred topic IDs.
6. The final three are the exact three eligible IDs shared by both independent top-three lists. If fewer than three are shared and eligible, no selection is made and no production queue is created.
7. GitHub validates hashes, schema, source/factual eligibility and the exact overlap. It does not choose, rank, fill, replace, or approve topics.
8. The project owner reviews completed videos and chooses which to publish. YouTube upload remains manual.

## Claude read-only handoff

Claude is not given write access and does not use an API. After the ChatGPT shortlist is committed and the workflow prepares the package, these two files are committed to the repository:
- `topic_selection/manual_evaluations/evaluation_package.json`
- `topic_selection/manual_evaluations/CLAUDE_EVALUATION_PROMPT.md`

Claude's connected GitHub integration may read ONLY those two exact files. It must not browse other repository content, including ChatGPT's shortlist or evaluation. Claude returns its strict JSON in the Claude conversation. The result is then transferred into the matching evaluation cycle by ChatGPT; Claude never writes to GitHub.

No ZIP upload is required. Because API use is excluded, Claude's web session still needs one user-started instruction to read the two files and perform the evaluation; GitHub Actions cannot silently invoke the Claude web app.

## Technical integrity

- A stable pool hash binds the discovery pool; a package hash binds the exact shortlisted topics and rubric.
- Both model evaluations must carry the exact same package hash.
- Every package topic must have exactly one evaluation.
- Each model returns up to three ranked eligible preferred topic IDs; no ineligible topic may be preferred.
- Missing, extra, duplicate, unknown or mismatched records are rejected.
- RSS and link reachability are discovery/check signals, not proof of claim support.
- At least one reliable source directly supporting the core claim is required; a second independent source is not mandatory.
- The configured minimum weighted score is 3.5; risk is reverse-oriented for weighted scoring.
- A two-point or greater difference on any criterion blocks that topic.
- The exact shared top three are the only permitted final choices. No score-based fallback or padding is allowed.
- GitHub validates model decisions; it does not make the editorial decision.

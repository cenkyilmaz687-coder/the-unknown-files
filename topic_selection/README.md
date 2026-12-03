# THE UNKNOWN FILES - Topic Selection

This folder contains the topic evaluation, source review, and selection system.

## Dynamic candidate count

- Candidate count is determined by the current `topics.json` file; there is no fixed 18-topic limit.
- Each generated `evaluation_package.json` records its actual `topic_count`.
- A stable SHA-256 `package_hash` binds the exact candidate list and rubric.
- ChatGPT and Claude must evaluate the same package snapshot and return the exact `package_hash`.
- Every package topic must have exactly one evaluation, matched by `topic_id`.
- Missing, extra, duplicate, unknown, or mismatched topic records are rejected.
- The tests cover packages containing 5, 18, 25, and 30 topics.

## Workflow

1. Run `python topic_selection/prepare_evaluation.py`.
2. Share the generated package and the corresponding model prompt with ChatGPT and Claude.
3. Keep the exact generated `evaluation_package.json` snapshot alongside both model evaluation JSON files in `manual_evaluations/`.
4. Run `python topic_selection/compare_evaluations.py --package ... --chatgpt ... --claude ...`.
5. The comparison automatically applies both models' source vetoes, independent-source counts, weighted scores, and disagreement rules, then selects the common top three.

The project owner chooses which completed video to publish. Source-by-source approval is not a user task; both models' source assessments are combined by the automated selection step.

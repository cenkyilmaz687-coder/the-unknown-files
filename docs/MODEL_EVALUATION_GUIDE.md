# Independent Model Evaluation — Operator Guide

## Purpose
Generate two separate, blind editorial assessments of the exact same candidate set. ChatGPT and Claude receive the same topic/source data and the same configured criteria. Neither model can approve a source or authorize publication.

## Files created by automation
After a successful workflow run, download the artifact named `the-unknown-files-research`. Inside it, open:
- `topic_selection/data/model_evaluations/evaluation_package.json`
- `topic_selection/data/model_evaluations/CHATGPT_EVALUATION_PROMPT.md`
- `topic_selection/data/model_evaluations/CLAUDE_EVALUATION_PROMPT.md`

The package contains the same topic IDs, summaries, candidate source URLs, publisher labels, link-check status, and source types for both models.

## Run the independent assessments
1. Open a new ChatGPT conversation. Attach/paste the evaluation package JSON and the ChatGPT prompt. Ask it to follow the prompt exactly and return only the requested JSON.
2. Open a separate Claude conversation. Attach/paste the same evaluation package JSON and the Claude prompt. Ask it to follow the prompt exactly and return only the requested JSON.
3. Save the two complete JSON responses as:
   - `chatgpt_evaluation.json`
   - `claude_evaluation.json`
4. Do not edit scores or veto fields manually. If either response is malformed, ask that model to correct only its JSON structure without changing its assessment.

## Validate and compare
Place both files in the repository under `topic_selection/data/model_evaluations/incoming/`, then run:

```bash
python topic_selection/compare_evaluations.py \
  --package topic_selection/data/model_evaluations/evaluation_package.json \
  --chatgpt topic_selection/data/model_evaluations/incoming/chatgpt_evaluation.json \
  --claude topic_selection/data/model_evaluations/incoming/claude_evaluation.json
```

The comparison tool validates exact topic coverage, criterion keys, 1–5 scores, veto fields, and source counts. It creates a JSON and Markdown comparison report. A veto from either model blocks a topic pending human source review. Large criterion gaps are flagged.

## Important rubric hold
The repository currently has nine configured criteria, while the previously agreed project brief described seven differently weighted criteria. The packet therefore marks the rubric as `needs_owner_alignment`. The models may provide diagnostic scores, but weighted rankings and final top-three selection are disabled until the project owner resolves this mismatch.

## Human approval and publication
Model opinions are advisory only. The human editor must open and assess source pages, confirm direct claim support and publisher independence, record approvals/rejections with notes, and resolve all vetoes. The project owner makes the final topic decision. Nothing is published without the owner's explicit approval.

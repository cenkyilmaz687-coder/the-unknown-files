# Manual model evaluation (free workflow)

This workflow does not call Anthropic or OpenAI APIs and does not incur API charges.

## 1. Freeze one candidate snapshot

1. Open the GitHub Actions run that generated the candidate list.
2. Download the `the-unknown-files-research` artifact.
3. Extract `topic_selection/data/model_evaluations/evaluation_package.json`.
4. Keep this exact file unchanged. ChatGPT and Claude must evaluate the same snapshot.

## 2. Run both evaluations

- Use `CHATGPT_EVALUATION_PROMPT.md` with ChatGPT and attach/paste the exact evaluation package.
- Use `CLAUDE_EVALUATION_PROMPT.md` with Claude and attach/paste the exact same package.
- Request strict JSON only. Do not let either model select the final three topics.
- Save the returned JSON without editing scores or veto decisions:
  - `chatgpt_evaluation.json`
  - `claude_evaluation.json`

## 3. Add the three files to this folder

Place these files in `topic_selection/manual_evaluations/`:

- `evaluation_package.json`
- `chatgpt_evaluation.json`
- `claude_evaluation.json`

Commit all three files to the `main` branch. The package snapshot must be the exact package both models evaluated. Do not replace it with a newer package while keeping older model responses.

## 4. Automatic comparison

The next GitHub Actions run detects all three files and runs `compare_evaluations.py`. It creates:

- `comparison/model_comparison.json`
- `comparison/model_comparison.md`

The comparison validates topic IDs, criterion keys and scores, reports weighted diagnostic averages and disagreements, and blocks a topic if either model vetoes it or reports zero substantiated independent sources.

If any of the three input files is missing, comparison is skipped safely. The ordinary discovery and research pipeline still runs.

## Important safeguards

- RSS records are discovery leads, not evidence.
- A reachable URL is not proof that a claim is supported.
- Model agreement is not human source approval.
- A model veto blocks a candidate pending human review; a non-veto does not approve it.
- Human editor source approval and project-owner topic approval remain mandatory.
- No script, video, upload or publication is authorized by this comparison.
- Keep secrets and API keys out of these files and out of the repository.

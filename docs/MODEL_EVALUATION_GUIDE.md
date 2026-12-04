# Independent Model Evaluation — Operator Guide

## Purpose
Generate two separate, blind editorial assessments of the exact same candidate set. ChatGPT and Claude receive the same topic/source data and the approved seven criteria. Neither model can approve a source or authorize publication.

## Files created by automation
After a successful workflow run, download the artifact named `the-unknown-files-research`. Inside it, open:
- `topic_selection/manual_evaluations/evaluation_package.json`
- `topic_selection/manual_evaluations/CHATGPT_EVALUATION_PROMPT.md`
- `topic_selection/manual_evaluations/CLAUDE_EVALUATION_PROMPT.md`
- `topic_selection/manual_evaluations/CLAUDE_HANDOFF.zip`

The package contains the same topic IDs, summaries, candidate source URLs, publisher labels, link-check status, and source types for both models.

## Approved scoring rubric
All criteria are scored from 1 to 5:
- Source verifiability: 25%
- Curiosity hook: 20%
- Shorts fit (45–60 seconds): 15%
- Visual potential: 15%
- Originality: 10%
- Bilingual fit: 10%
- Risk: 5% (lower raw score is better; 1 means low risk, 5 means high risk)

Minimum eligible weighted score is 3.5 inclusive. Source support is a veto: a topic cannot advance unless at least one reliable source directly supports its core claim. A second independent source is not mandatory. The AI research check must pass; there is no separate human source-approval stage.

## Run the independent assessments
1. Open a new ChatGPT conversation. Attach/paste the evaluation package JSON and the ChatGPT prompt. Ask it to follow the prompt exactly and return only the requested JSON.
2. Open a separate Claude conversation. Attach/paste the same evaluation package JSON and the Claude prompt. Ask it to follow the prompt exactly and return only the requested JSON.
3. Save the two complete JSON responses as:
   - `chatgpt_evaluation.json`
   - `claude_evaluation.json`
4. Do not edit scores or veto fields manually. If either response is malformed, ask that model to correct only its JSON structure without changing its assessment.

## Validate and compare
Place both files in `topic_selection/manual_evaluations/` beside the exact `evaluation_package.json`, then run the GitHub Actions workflow. It performs the comparison and creates the production queue automatically.

The workflow validates exact topic coverage, all seven criterion keys, 1–5 scores, veto fields, source-support status and material score disagreements. It creates comparison reports, a common selection and a production queue. A source veto from either model blocks a topic. There is no separate human source or topic approval step.

## Production and publication
After consensus, the production workflow prepares bilingual scripts and production inputs. Actual visual assets and complete license records are required before rendering. Both completed videos are delivered to the project owner. The owner watches them and chooses which to publish. YouTube upload remains manual.

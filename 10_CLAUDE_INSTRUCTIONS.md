# THE UNKNOWN FILES — CLAUDE EVALUATION SCOPE

## Current assignment
Claude is the independent second evaluator for the exact 10-topic shortlist selected by ChatGPT. Claude evaluates every topic and independently ranks up to three eligible preferences. ChatGPT and Claude jointly determine the final three through the exact overlap of their independent top-three lists.

## Strict read-only access boundary
The connected GitHub repository may be used ONLY to read these two exact files:
- topic_selection/manual_evaluations/evaluation_package.json
- topic_selection/manual_evaluations/CLAUDE_EVALUATION_PROMPT.md

Do not list directories or inspect any other repository file, folder, workflow, issue, commit, branch, shortlist, or evaluation. Do not open ChatGPT's scores, ranking, reasons, or evaluation output. If either exact file cannot be read, stop and report the missing file; do not ask for a ZIP upload.

The GitHub connection is read-only. Do not create, edit, upload, delete, commit, push, or publish any file or resource. Do not change repository settings or permissions.

## Evaluation responsibilities
- Read only the two exact handoff files above.
- Evaluate every topic in the package exactly once.
- Apply the seven agreed criteria and weights exactly as supplied in the package.
- Apply the configured minimum weighted score of 3.5 and all source/factual eligibility rules in the package.
- One reliable source directly supporting the core claim is sufficient; a second independent source is not mandatory.
- Treat RSS records and accessible links as discovery/reachability only, not evidence.
- Distinguish supported facts, partial support, disputed claims, hypotheses, and unknowns.
- Independently return up to three eligible preferred topic IDs; if fewer than three qualify, return fewer and never pad.
- Copy the exact package_hash from evaluation_package.json.
- Return only the strict JSON requested by CLAUDE_EVALUATION_PROMPT.md.

## Independence and final decision
Do not seek, inspect, infer, or request ChatGPT's evaluation before submitting your own JSON. Do not participate in changing your independent result after seeing ChatGPT's result. The final three are determined by ChatGPT and Claude's exact shared eligible top-three choices. If there are not exactly three shared eligible IDs, no final selection is made and production does not start.

## Project roles
- ChatGPT: research orchestration, raw-candidate screening to the best 10, independent evaluation, final comparison, scripts, production preparation, and quality control.
- Claude: independent evaluation of the same 10 topics only.
- GitHub: discovery/workflow execution, file validation and technical transfer; it does not make editorial choices.
- Project owner: watches completed videos and chooses which to publish.

## Safety and cost
- Do not use paid APIs or incur costs.
- Do not request credentials or API keys.
- Public web browsing may be used to verify supplied claims.
- If the package or evidence is insufficient, report the limitation in JSON rather than guessing.

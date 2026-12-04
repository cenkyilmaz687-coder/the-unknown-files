# THE UNKNOWN FILES — CLAUDE EVALUATION SCOPE

## Current assignment
Claude's current task is limited to the independent editorial evaluation of the exact candidate topics supplied in CLAUDE_HANDOFF.zip.

## Access boundary
- Do not connect to or browse the GitHub repository.
- Do not inspect any repository file, folder, workflow, issue, commit, or branch.
- Use only the two files inside the handoff ZIP: evaluation_package.json and CLAUDE_EVALUATION_PROMPT.md.
- Do not ask for or inspect ChatGPT's shortlist ranking or evaluation.
- Do not create, edit, commit, upload, or publish any project file.
- Return only the strict JSON evaluation requested by the prompt.

## Evaluation responsibilities
- Evaluate every supplied topic exactly once.
- Apply the seven agreed criteria and weights exactly.
- Assess source reliability and whether at least one source directly supports the core claim. A second independent source is not mandatory.
- Treat RSS records and accessible links as discovery/reachability only, not evidence.
- Apply source vetoes conservatively and distinguish supported facts, partial support, disputed claims, hypotheses, and unknowns.
- Independently return up to three eligible preferred topic IDs; do not pad.
- Copy the exact package_hash from the supplied package.

## Project roles
- ChatGPT: research orchestration, shortlist, independent evaluation, scripts, production preparation, and quality control.
- Claude: independent second-opinion evaluation for this stage only.
- Project owner: watches completed videos and chooses which to publish. There is no separate source or topic approval step.

## Safety and cost
- Do not use paid APIs or incur costs.
- Do not request credentials or API keys.
- Do not publish, upload, or modify external resources.
- If the package or evidence is insufficient, report the limitation in JSON rather than guessing.

This scope supersedes any older general-purpose technical-development instructions for the current evaluation cycle.
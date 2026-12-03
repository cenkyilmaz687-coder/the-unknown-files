# THE UNKNOWN FILES — Topic Selection Automation

## What runs automatically

1. RSS discovery and duplicate filtering.
2. Research/source-verification pipeline and import of verified candidates.
3. Generation of one evaluation package, its SHA-256 hash, and matching ChatGPT/Claude prompts.
4. Creation of CLAUDE_HANDOFF.zip containing the exact pinned package and matching Claude prompt.
5. Strict validation of both model JSON files: model name, package hash, rubric, every topic exactly once, all seven criterion scores, veto fields, source counts, and fact status.
6. Weighted score calculation, risk-direction correction, veto checks, disagreement checks, and common top-three selection.
7. JSON and Markdown selection reports are saved in topic_selection/manual_evaluations/comparison/ and uploaded as a workflow artifact.

## What still requires a person

- ChatGPT's semantic first-pass screening of the discovery pool to at most 10 candidates.
- Claude's independent evaluation. The project currently uses the free/manual Claude interface and has no Anthropic API integration or API credential. GitHub Actions cannot submit prompts to a Claude account's web UI. No paid API call is made.
- Uploading the exact evaluation_package.json, ChatGPT's chatgpt_evaluation.json, and Claude's claude_evaluation.json into topic_selection/manual_evaluations/ and committing them to main.

## Claude handoff

1. Download the the-unknown-files-research artifact from the GitHub Actions run.
2. Inside it, use topic_selection/manual_evaluations/CLAUDE_HANDOFF.zip.
3. Upload that ZIP to Claude. The matching prompt is inside the ZIP.
4. Save Claude's strict JSON response as claude_evaluation.json.
5. Put these three exact files in topic_selection/manual_evaluations/:
   - evaluation_package.json
   - chatgpt_evaluation.json
   - claude_evaluation.json
6. Commit the files to main. The existing GitHub Actions workflow will validate both evaluations, compare them, and create the common top-three report automatically.

The package must not be regenerated or replaced between the two model evaluations. The workflow therefore preserves a committed package instead of overwriting it with a new discovery run.

## Automatic common top-three rules

A topic is eligible only if both models:
- evaluated the exact same package hash;
- set source_veto to false;
- report at least one reliable independent source;
- reach the configured minimum weighted score (3.5) individually;
- do not differ by 2 or more points on any criterion; and
- do not classify the core fact as disputed or unverified.

Eligible topics are ordered by the mean of the two weighted scores. If fewer than three qualify, the system returns fewer than three; it never pads the list. partially_supported topics may qualify but carry a visible caveat for script writing.

The three selected topics are the joint ChatGPT/Claude shortlist. The project owner still chooses which completed video to publish.

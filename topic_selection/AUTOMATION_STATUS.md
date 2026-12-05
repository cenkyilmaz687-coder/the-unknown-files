# THE UNKNOWN FILES — Topic Selection Automation

## Agreed responsibility split

1. GitHub discovery collects a dynamic raw candidate pool. It does not choose the editorial shortlist.
2. ChatGPT reviews the full raw pool and filters it to exactly 10 topics for THE UNKNOWN FILES. If fewer than 10 genuinely qualify, it does not pad and the cycle stops before Claude evaluation.
3. The selected 10 topics are frozen into one evaluation package with a package hash. The package contains no ChatGPT scores, ranking, reasons, or preferred choices.
4. ChatGPT and Claude independently research and evaluate the exact same package.
5. Each model returns its own ranked list of up to three eligible topics.
6. ChatGPT and Claude jointly determine the final three through the exact overlap of their independent top-three lists. If there are not exactly three shared eligible topics, selection stops.
7. GitHub validates and transfers data only. It never makes editorial selections, fills missing choices, or substitutes topics.
8. The owner reviews completed videos and chooses which to publish. YouTube upload remains manual.

## Model stages without paid APIs

- ChatGPT performs the raw-pool screening to 10 and its independent evaluation in the ChatGPT conversation. GitHub Actions does not call a paid model API.
- Claude performs its independent evaluation in the Claude web project. No Anthropic API key or paid API call is used.
- After the package is prepared, the workflow commits only the two Claude handoff files listed below. Claude's connected GitHub integration reads those exact files in read-only mode.
- Claude must not browse any other repository file or directory, and must never inspect ChatGPT's evaluation.
- Claude returns strict JSON in its conversation. It does not create or modify repository files. ChatGPT transfers the returned JSON into the matching evaluation cycle.
- API-free operation is not a silent background invocation: a user must start the Claude web conversation with the prepared instruction. This is the unavoidable trigger when no API or supported automation endpoint is used.

## Claude handoff files

- `topic_selection/manual_evaluations/evaluation_package.json`
- `topic_selection/manual_evaluations/CLAUDE_EVALUATION_PROMPT.md`

These files contain the exact shortlist, sources, seven criteria, weights, eligibility rules and package hash. The evaluation package is built only from ChatGPT's selected topic IDs and does not contain ChatGPT's scores or preferences.

## Operating sequence

1. Run the GitHub Actions workflow to generate the raw candidate pool and the ChatGPT first-pass shortlist prompt.
2. ChatGPT reads the complete candidate pool, researches/filter candidates and returns a `chatgpt_shortlist.json` with the exact pool hash and up to 10 selected IDs.
3. Commit the matching candidate pool and `chatgpt_shortlist.json` to `topic_selection/manual_evaluations/`.
4. Run the workflow again. It validates the shortlist, builds the shared evaluation package, and commits the two Claude handoff files to the repository.
5. In the Claude project, send the single evaluation instruction. Claude reads only the two exact handoff files through its read-only GitHub connection, independently evaluates every topic and returns strict JSON in the conversation.
6. ChatGPT independently evaluates the same package, receives Claude's JSON from the user, validates both results, and determines whether exactly three eligible preferences overlap.
7. If the exact three-way overlap is confirmed, GitHub prepares the production queue and bilingual production packs. If not, no production queue is created.
8. The owner reviews completed videos and chooses which to publish. Uploading to YouTube remains manual.

## Consensus eligibility

Each model must evaluate the exact same package hash, evaluate every package topic exactly once, set source_veto=false for each preferred topic, identify at least one reliable source directly supporting each preferred topic's core claim, meet the configured weighted-score threshold of 3.5, avoid a two-point or greater score gap on any criterion, and not classify the core fact as disputed or unverified.

Final selection is valid only when exactly three eligible topic IDs are common to both independently ranked top-three lists. A score ranking cannot fill an overlap gap. If exact three-way overlap is absent, the workflow reports incomplete consensus and stops before production.

## Final owner decision

There is no separate source-approval or topic-approval step. Both completed language versions are delivered to the owner. The owner watches the videos and chooses which to publish. Uploading to YouTube remains manual.

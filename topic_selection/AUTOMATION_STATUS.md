# THE UNKNOWN FILES — Topic Selection Automation

## Automated stages

1. RSS discovery collects possible topics and filters duplicate links/titles. RSS entries are leads, not evidence.
2. Source search discovers candidate publications and checks link reachability. A reachable link is not proof that a publisher is reliable or that a claim is supported.
3. ChatGPT reviews the candidate pool and selects up to 10 topics for the evaluation cycle. Fewer than 10 are allowed; the list is never padded.
4. The exact shortlist and scoring rubric are frozen into one evaluation package with a package hash.
5. ChatGPT and Claude independently research and evaluate the same package. The comparison tools reject missing, extra, duplicate, mismatched or invalid records.
6. Each model independently submits its ranked top three. The selector accepts only the exact three topic IDs present in both lists and passing all eligibility gates.
7. If fewer than three eligible shared choices exist, selection status is `consensus_incomplete`; no topics are selected and no production queue is created. GitHub never fills or substitutes choices.
8. For a confirmed exact three-topic consensus, the production queue and bilingual production packs can be prepared. The owner chooses which completed videos to publish.

## Model stages that remain manual

- ChatGPT performs the shortlist and its independent evaluation in the ChatGPT conversation. GitHub Actions does not call a paid model API.
- Claude performs its independent research and evaluation in the Claude web interface. There is no Anthropic API integration or API credential in this workflow.
- Claude may browse public sources to verify claims, but must not access the GitHub repository or private project files.
- Each important factual claim must have at least one reliable source that directly supports it. A second independent source is not mandatory. RSS records, search results and link reachability are not proof.
- Separate human source approval and separate owner topic approval are not required. The owner reviews completed videos and chooses which to publish.

## Operating sequence

1. Run the GitHub Actions workflow. In a new discovery cycle, its artifact contains the candidate pool and ChatGPT shortlist prompt. In a pinned cycle, discovery is skipped to preserve the fixed pool.
2. ChatGPT returns `chatgpt_shortlist.json` with the exact pool hash and no more than 10 selected IDs.
3. Commit `candidate_pool.json` and `chatgpt_shortlist.json` to `topic_selection/manual_evaluations/`.
4. Run the workflow again. It validates the shortlist, creates the shared evaluation package and generates `CLAUDE_HANDOFF.zip`.
5. Download the workflow artifact `the-unknown-files-research`. Inside `topic_selection/manual_evaluations/`, find `CLAUDE_HANDOFF.zip`. It contains only `evaluation_package.json` and `CLAUDE_EVALUATION_PROMPT.md`.
6. Upload that ZIP to Claude and paste the prompt if Claude does not read both files automatically. Claude returns strict JSON; save it as `claude_evaluation.json`.
7. Place `claude_evaluation.json` beside the exact matching package and ChatGPT evaluation, then run the workflow. GitHub validates the exact shared three; incomplete overlap creates no production queue.
8. For confirmed consensus, the production pack contains bilingual scripts, narration files, voiceover input, source register, scene timings and visual prompts. Actual visual files and complete rights records are still required before rendering.

## Consensus eligibility

Each model must evaluate the exact same package hash, evaluate every package topic exactly once, set source_veto=false for each preferred topic, identify at least one reliable source directly supporting each preferred topic's core claim, meet the configured weighted-score threshold (3.5), avoid a two-point or greater score gap on any criterion, and not classify the core fact as disputed or unverified.

Final selection is valid only when exactly three eligible topic IDs are common to both independently ranked top-three lists. A score ranking cannot fill an overlap gap. If exact three-way overlap is absent, the workflow reports incomplete consensus and stops before production.

## Final owner decision

There is no separate source-approval or topic-approval step. Both completed language versions are delivered to the owner. The owner watches the videos and chooses which to publish. Uploading to YouTube remains manual.

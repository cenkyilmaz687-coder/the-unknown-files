# THE UNKNOWN FILES — Topic Selection Automation

## Automated stages

1. RSS discovery collects possible topics and filters duplicate links/titles. RSS entries are leads, not evidence.
2. Source search discovers candidate publications and checks link reachability. A reachable link is not proof that a publisher is reliable or that a claim is supported.
3. ChatGPT reviews the candidate pool and selects up to 10 topics for the evaluation cycle. Fewer than 10 are allowed; the list is never padded.
4. The exact shortlist and scoring rubric are frozen into one evaluation package with a package hash.
5. ChatGPT and Claude independently evaluate the same package. The comparison tools reject missing, extra, duplicate, mismatched or invalid records.
6. The consensus selector applies each model's source veto, factual-status checks, score threshold and material-disagreement rules. It selects up to three eligible topics and never pads the result.
7. The production queue is created only for consensus topics. Bilingual production packs are generated for matching committed briefs.
8. Research, evaluation and production artifacts are uploaded by GitHub Actions.

## Model stages that remain manual

- ChatGPT performs the semantic shortlist and its independent evaluation in the ChatGPT conversation. GitHub Actions does not call a paid model API.
- Claude performs its independent evaluation in the Claude web interface. There is no Anthropic API integration or API credential in this workflow.
- Each important factual claim must have at least one reliable source that directly supports it. A second independent source is not mandatory. RSS records, search results and link reachability are not proof.
- Separate human source approval and separate owner topic approval are not required. The owner reviews completed videos and chooses which to publish.

## Operating sequence

1. Run the GitHub Actions workflow. In the initial discovery cycle, its artifact contains the candidate pool and ChatGPT shortlist prompt. In a pinned cycle, fresh discovery is skipped so the same fixed topic set can be evaluated.
2. ChatGPT returns chatgpt_shortlist.json with the exact pool hash and no more than 10 selected IDs.
3. Commit candidate_pool.json and chatgpt_shortlist.json to topic_selection/manual_evaluations/.
4. Run the workflow again. It validates the shortlist, prepares the shared evaluation package and creates CLAUDE_HANDOFF.zip.
5. Upload CLAUDE_HANDOFF.zip to Claude. The ZIP contains only evaluation_package.json and CLAUDE_EVALUATION_PROMPT.md.
6. Save Claude's response as claude_evaluation.json beside the matching ChatGPT evaluation and package. The next workflow run validates both evaluations, creates the consensus selection and prepares the production queue.
7. The production pack contains bilingual scripts, narration files, voiceover input, source register, scene timings, visual prompts and a scene-rights draft. Actual visual files and complete rights records are still required before rendering.

## Consensus eligibility

A topic is eligible only if both models:
- evaluated the exact same package_hash;
- set source_veto to false;
- identify at least one reliable source directly supporting a key claim;
- individually meet the configured weighted-score threshold (3.5);
- do not differ by 2 or more points on any criterion; and
- do not classify the core fact as disputed or unverified.

Eligible topics are ranked by the mean of both weighted scores. Fewer than three eligible topics means fewer than three are returned; the system never pads the list. Partially supported topics may qualify only with a clear caveat and without presenting unsupported details as facts.

## Final owner decision

There is no separate source-approval or topic-approval step. Both completed language versions are delivered to the owner. The owner watches the videos and chooses which to publish. Uploading to YouTube remains manual.

# THE UNKNOWN FILES — Topic Selection Automation

## Automated stages

1. RSS discovery keeps a history and filters duplicate links/titles.
2. GDELT/Bing source search finds candidate publications and checks URL reachability. This is source discovery, not fact verification.
3. prepare_shortlist.py creates a hashed candidate pool and a ChatGPT shortlist prompt.
4. apply_shortlist.py validates ChatGPT's shortlist: exact pool hash, known unique IDs, one reason per selected topic, and a hard maximum of 10. It never pads the list.
5. prepare_evaluation.py creates the exact shared evaluation package and matching ChatGPT/Claude prompts from those shortlisted topics.
6. GitHub Actions prepares CLAUDE_HANDOFF.zip with the pinned package and matching Claude prompt.
7. compare_evaluations.py validates both model JSON files. select_common_topics.py applies vetoes, independent-source counts, score thresholds, fact status, and disagreement rules, then writes common_selection.json and common_selection.md.
8. The selection reports are included in the GitHub Actions artifact.

## Model stages that remain manual

- ChatGPT must perform the semantic first-pass shortlist and its independent seven-criterion evaluation in the ChatGPT conversation. GitHub Actions does not call a paid model API.
- Claude must perform its independent evaluation in the Claude web interface. There is no Anthropic API integration or API credential in this free/manual workflow.
- The source search module only discovers candidate sources and checks whether links open. ChatGPT and Claude provide independent assessments, but these are opinions rather than editorial approvals. A human editor must still approve at least one reliable, independent source that directly supports the core claim before production.
- The project owner chooses which completed video to publish.

## Operating sequence

1. Run the GitHub Actions workflow. Its artifact contains candidate_pool.json and CHATGPT_SHORTLIST_PROMPT.md.
2. Use that prompt in ChatGPT. Return strict JSON as chatgpt_shortlist.json with the exact pool_hash and no more than 10 selected IDs.
3. Put candidate_pool.json and chatgpt_shortlist.json in topic_selection/manual_evaluations/ and commit them to main. The assistant can perform the repository file update when the JSON is provided in chat.
4. The next workflow run validates the shortlist and creates the shared evaluation package. Its artifact contains CLAUDE_HANDOFF.zip.
5. Upload CLAUDE_HANDOFF.zip to Claude and request the JSON specified in its prompt. The ZIP contains only the exact evaluation package and Claude prompt; no GitHub repository access is required.
6. Send claude_evaluation.json back in this chat. The ChatGPT evaluation JSON and Claude JSON are saved beside the exact evaluation_package.json. GitHub Actions validates both, generates the common top three, and prepares the production queue.

## Common top-three rules

A topic is eligible only if both models:
- evaluated the exact same package_hash;
- set source_veto to false;
- report at least one reliable independent source;
- individually meet the configured weighted-score threshold (3.5);
- do not differ by 2 or more points on any criterion; and
- do not classify the core fact as disputed or unverified.

Eligible topics are ranked by the mean of both weighted scores. Fewer than three eligible topics means fewer than three are returned; the system never pads the list. partially_supported topics may qualify but carry a visible script caveat.

The committed candidate pool and evaluation package are immutable snapshots for that cycle. A source-review approval and the project owner's topic/video approvals remain mandatory before final production render. For a new cycle, replace the candidate_pool.json, chatgpt_shortlist.json, evaluation_package.json, chatgpt_evaluation.json, and claude_evaluation.json files together so no old model output can be paired with a new candidate set.

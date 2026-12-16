# THE UNKNOWN FILES — Topic Selection Automation

## Responsibility split
1. GitHub discovery collects a dynamic raw candidate pool. It does not choose the editorial shortlist.
2. ChatGPT screens the full raw pool and selects the best 10 eligible topics. If fewer than 10 qualify, no padding; stop.
3. The exact 10 are frozen into a package hash.
4. ChatGPT and Claude independently evaluate the same package and preserve their independent JSON outputs unchanged.
5. After both outputs exist, ChatGPT and Claude review each other's results, discuss differences, and explicitly agree on exactly three eligible topics. Exact list intersection is NOT a consensus mechanism.
6. ChatGPT records the agreement in `topic_selection/manual_evaluations/joint_consensus.json`; it must include both explicit confirmations, package hash, three unique IDs, rationales, resolved objections and discussion summary.
7. GitHub validates the record and creates the production queue only if every gate passes. If there is no agreement, no queue.
8. The owner reviews completed videos and chooses what to publish. YouTube upload remains manual.

## API-free Claude handoff
Claude evaluates in its own web Project using its existing read-only GitHub connection. No API, API key, ZIP upload or paid API call. Claude may read only:
- `topic_selection/manual_evaluations/evaluation_package.json`
- `topic_selection/manual_evaluations/CLAUDE_EVALUATION_PROMPT.md`

The user must start Claude's web conversation; GitHub Actions cannot silently invoke Claude web. Claude returns strict JSON in the conversation; ChatGPT transfers it into the matching cycle. Joint deliberation starts only after both independent evaluations are complete.

## Eligibility and production gates
Each final topic must:
- belong to the frozen evaluation package;
- have source_veto=false and at least two independent reliable direct supporting sources in BOTH model evaluations;
- have fact_status other than disputed/unverified in BOTH evaluations;
- meet the weighted score threshold of 3.5 in BOTH evaluations;
- have no criterion score gap of 2 or more between models;
- include a joint rationale and objections_resolved list.

The joint record must have schema_version 1.0, decision_method explicit_joint_deliberation, selection_status consensus_confirmed, final_top_three_selected=true, confirmations.chatgpt=true and confirmations.claude=true, and a substantive joint_discussion summary. Exactly three unique topics are mandatory. GitHub validates; it never selects or substitutes.

## Output
Three agreed topics create six video outputs: Turkish narration with English subtitles for the Turkish channel, and English narration for the global channel (Turkish subtitles optional). Owner reviews completed videos; upload is manual.

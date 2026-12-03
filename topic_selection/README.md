# THE UNKNOWN FILES - Topic Selection

This folder contains the candidate screening, model evaluation, source assessment, and common topic selection workflow.

## Dynamic candidate count

- Discovery can produce any number of candidates.
- A stable pool_hash binds the exact first-pass candidate pool.
- ChatGPT selects at most 10 topics. Fewer than 10 are allowed; the shortlist is never padded.
- A stable SHA-256 package_hash binds the exact shortlisted topics and rubric.
- ChatGPT and Claude must evaluate the same package snapshot.
- Every package topic must have exactly one evaluation, matched by topic_id.
- Missing, extra, duplicate, unknown, or mismatched records are rejected.

## Workflow

1. Run python topic_selection/prepare_shortlist.py.
2. Use the generated candidate_pool.json and CHATGPT_SHORTLIST_PROMPT.md in ChatGPT.
3. Save the response as chatgpt_shortlist.json and validate/apply it with python topic_selection/apply_shortlist.py.
4. Run python topic_selection/prepare_evaluation.py against the generated shortlisted_topics.json.
5. Give the exact package and Claude prompt to Claude. The GitHub workflow creates CLAUDE_HANDOFF.zip.
6. Once both model JSON files are present, compare_evaluations.py validates them and select_common_topics.py generates the common top three.

Source discovery and link reachability are automated, but a reachable URL is not proof. ChatGPT and Claude independently assess claim support and source independence. The user does not need to approve sources one by one.

The project owner chooses which completed video to publish.

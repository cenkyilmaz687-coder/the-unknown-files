# THE UNKNOWN FILES — Topic Selection

## Agreed editorial flow
1. GitHub gathers a dynamic raw candidate pool; it does not select topics.
2. ChatGPT reviews the complete pool and selects the best 10 genuinely eligible topics. If 10 do not qualify, do not pad.
3. Those 10 are frozen into one package with a package hash.
4. ChatGPT and Claude independently evaluate every topic in that exact package. Their independent JSON outputs and original top-three rankings are preserved unchanged.
5. ChatGPT and Claude then conduct evidence-led joint deliberation. They review each other's reasons, challenge factual support and risks, and compare the proposed choices with the strongest eligible alternatives.
6. Identical independent top threes do not bypass deliberation; different top threes do not force disagreement. Models must never manufacture different choices, scores or objections. Each may keep or revise a preference only for a reasoned, evidence-based explanation.
7. Exactly three topics must receive explicit confirmation from both models. The final three are not determined by list intersection and may differ from either independent list.
8. If exactly three eligible topics are not mutually agreed, status remains pending and production is blocked. No padding or substitution.
9. ChatGPT records the explicit decision in `topic_selection/manual_evaluations/joint_consensus.json`. The record includes the package hash, exactly three IDs, per-topic rationale, resolved objections, discussion summary, and explicit confirmations from both models.
10. GitHub validates the joint record and technical eligibility, then prepares the production queue. GitHub never chooses topics.
11. Three topics produce six outputs: Turkish narration + English subtitles for the Turkish channel; English narration for the global channel (Turkish subtitles optional). The owner reviews the finished videos and manually uploads.

## API-free Claude handoff
Claude uses its own web Project and its existing read-only GitHub connection. No Anthropic API, API key, ZIP upload or paid API call is used. During Phase A Claude must read only:
- `topic_selection/manual_evaluations/evaluation_package.json`
- `topic_selection/manual_evaluations/CLAUDE_EVALUATION_PROMPT.md`

A user-started Claude Project message is required because a web subscription cannot be silently invoked by GitHub Actions. Claude returns its independent JSON in the conversation; ChatGPT transfers it to the repository. Phase B begins only after both independent results exist; ChatGPT supplies its discussion brief in the Claude Project conversation.

## Technical gates
- Package hash must match across both independent evaluations and joint consensus.
- Every package topic must have exactly one evaluation from each model.
- A preferred/final topic must have at least two independent reliable sources directly supporting its core claim; one source is not sufficient.
- Either model's source veto, disputed/unverified fact status, score below 3.5, or criterion gap of 2 or more blocks that topic.
- Exactly three unique IDs from the frozen package are required in the joint decision.
- Both explicit confirmations and a substantive discussion record are mandatory.
- Missing, invalid or pending consensus never creates a production queue.

## Project roles
ChatGPT handles editorial orchestration and technical implementation. Claude is independent evaluator and deliberation partner. GitHub validates and transfers. The owner decides publication only after reviewing completed videos.

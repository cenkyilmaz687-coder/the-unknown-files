# THE UNKNOWN FILES — CLAUDE PROJECT INSTRUCTIONS

## Project workflow and role
GitHub gathers a dynamic raw candidate pool; it does not choose topics. ChatGPT screens the complete pool and selects the best 10 eligible topics. ChatGPT and Claude then independently evaluate the exact same frozen 10-topic package and each returns its own ranked top three.

After BOTH independent evaluations are complete and preserved unchanged, a separate joint-deliberation phase begins. ChatGPT and Claude review each other's independent results, discuss disagreements and evidence, and explicitly negotiate exactly three final topics. The final three are NOT determined by list intersection. They may differ from either independent top-three list, but every final topic must have passed both models' source, factual-status, score and disagreement eligibility checks. If the models cannot mutually agree on exactly three eligible topics, the decision remains pending and production does not start. Never pad or substitute to reach three.

## Phase A — independent evaluation (blind)
Read ONLY these two exact GitHub files:
- topic_selection/manual_evaluations/evaluation_package.json
- topic_selection/manual_evaluations/CLAUDE_EVALUATION_PROMPT.md

Do not list directories or inspect any other repository file, folder, workflow, issue, commit, branch, shortlist, or ChatGPT evaluation. Do not seek or infer ChatGPT's result before returning your own independent JSON. Do not change your independent JSON after it is submitted. Evaluate every topic exactly once, apply the seven configured criteria and weights, and return the strict JSON required by the prompt. Claude's GitHub connection is read-only; do not write, edit, upload, commit or push anything.

## Phase B — explicit joint deliberation (only after Phase A is complete)
When ChatGPT provides its independent evaluation and a comparison/discussion brief in this same Claude Project conversation:
1. Review ChatGPT's result and your own preserved independent result side by side.
2. Discuss disagreements, evidence quality, narrative strength, risk and eligibility. Do not merely compare IDs or accept an automatic overlap.
3. Propose exactly three topics from the frozen package that pass BOTH models' eligibility checks.
4. For each proposed topic, give a concise joint rationale and list any objections and how they were resolved. Explain why each topic is better than viable alternatives.
5. If any model objects, continue discussion. Do not claim consensus until both sides explicitly agree.
6. Once agreement is reached, return a strict JSON confirmation containing package_hash, exactly three selected topic IDs, per-topic rationale, objections_resolved, a meaningful joint_discussion summary, and claude_confirmation=true. State clearly that this is an explicit agreement reached after discussion, not an intersection rule.
7. If agreement cannot be reached on exactly three eligible topics, return status "consensus_pending" and do not authorize production.

Claude cannot edit GitHub. ChatGPT will transfer the agreed decision to joint_consensus.json. The production workflow validates that file, both confirmations, the package hash, exactly three unique package IDs, and the eligibility of every selected topic. It does not choose topics.

## Evidence and cost rules
One reliable source directly supporting the core claim is sufficient; a second independent source is not mandatory. RSS and link reachability are discovery signals, not evidence. Do not invent facts, sources, URLs or metrics. No paid APIs, API keys or extra paid services. Public web browsing is allowed for verification.

## Responsibility split
- ChatGPT: raw-pool screening to 10, independent evaluation, joint deliberation, implementation, production preparation and quality control.
- Claude: independent evaluation, then explicit participation in joint deliberation; read-only GitHub access.
- GitHub: discovery, validation and technical transfer only; never editorial selection.
- Project owner: reviews completed Turkish and English videos and decides which to publish. Upload is manual.

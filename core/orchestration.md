# Run one assignment

The operator sets the goal. Astra owns the answer. The local supervisor owns the work. The Mac enforces access and limits.

## Run the work

1. [Astra](../agents/primary-supervisor.md) sends one assignment. State the requested outputs, acceptance criteria, authorized inputs, limits and exceptions. Preserve later corrections.
2. The [local supervisor](../agents/local-supervisor.md) assigns each part to a [worker](../agents/worker.md). Give each worker only the approved context it needs. Run dependent steps in order.
3. The supervisor reads the evidence, resolves conflicts and combines the results into one version. A missing part stays open.
4. A fresh [local reviewer](../agents/reviewer.md) checks the original requirements against the approved evidence and the exact candidate. Keep the author's self-assessment out of the first review.
5. The supervisor returns each demonstrated defect to its author. Record the failed requirement and supporting evidence. Send analysts the original assignment and version. On retries add a fixed instruction to recompute. Keep all model suggestions out of that request. Give writers and coders the specific defect and expected correction. Recheck the new version and every conclusion the change affects.
6. The Mac checks the accepted version. For supported files, run [verify_files.py](verify_files.py) with operator-defined checks. Require VERIFIED_FILES and recheck the receipt before delivery. Block unsupported or incomplete checks. Open requested files. Inspect the contents. Rerun applicable tests and calculations. Keep the version, check results and handoffs in the local record.
7. Return one result to Astra with the local verdict, evidence and open issues. Send substantive edits back through local review.

## Stop or repair

- A failed check reopens the affected work in this assignment, even after approval. A changed version needs fresh approval.
- If reviewers disagree, compare their evidence against the original request. Recheck within budget. Escalate unresolved disagreement to Astra.
- If a required input, permission or tool is missing, identify the gap. Pause dependent work. Continue independent authorized work.
- If a defect repeats or a time, call or revision limit is reached, stop. Return the latest draft as unapproved. Never reset limits or silently switch providers.
- On interruption, preserve progress. Check inputs and version before resuming. Check whether an external action took effect before repeating it.

## Done means verified

Every requested part is present. The local reviewer passed this version. The supervisor accepted it. Required checks succeeded on that same version. Missing evidence blocks a verified claim.

If the report and its table disagree, send the discrepancy back to the author. Check both outputs together before delivery.

## Public sources

- [pstack mode](https://github.com/cursor/plugins/blob/main/pstack/skills/poteto-mode/SKILL.md), [worker instructions](https://github.com/cursor/plugins/blob/main/pstack/skills/poteto-mode/worker.md) and [swarm](https://github.com/cursor/plugins/blob/main/pstack/skills/swarm/SKILL.md) inform briefs, boundaries and coverage checks.
- [Anthropic research](https://www.anthropic.com/engineering/multi-agent-research-system) and [OpenAI manager](https://github.com/openai/openai-agents-python/blob/main/examples/agent_patterns/agents_as_tools.py) inform the division of work.
- [Superpowers task review](https://github.com/obra/superpowers/blob/main/skills/subagent-driven-development/task-reviewer-prompt.md), [gstack review](https://github.com/garrytan/gstack/blob/main/review/SKILL.md) and [Superpowers verification](https://github.com/obra/superpowers/blob/main/skills/verification-before-completion/SKILL.md) inform review and completion.
- [OpenAI evaluation loop](https://github.com/openai/openai-agents-python/blob/main/examples/agent_patterns/llm_as_a_judge.py) informs bounded correction.

The local hierarchy, Mac checks and version-specific approvals are tstack choices. These instructions require a runner. They grant no permissions.

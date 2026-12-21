# tstack

A place to build repeatable methods for research and everyday work. Start with the task you need to finish. The folders organize the methods behind it.

## What works today

Run one supplied-text assignment through a local supervisor, one specialist and a fresh reviewer. Keep the original assignment and all review records. File generation is separate. Run the file checker explicitly for supported outputs. The examples below use fictional inputs.

A chat does not automatically run these commands. The runner does not load personal notes, browse, execute worker code or publish results. Keep configuration, task records and generated files outside this repository.

## Where to start

For a question about missing data in a cohort study, use social epidemiology to define the study population and statistics to assess the method. Keep the actual study materials in their approved location.

- [Social epidemiology](domains/social-epidemiology/DOMAIN.md)
- [Statistics](domains/statistics/DOMAIN.md)
- [Investing](domains/investing/DOMAIN.md)
- [Cooking](domains/cooking/DOMAIN.md)
- [Life planning](domains/life-planning/DOMAIN.md)

## Where a new method belongs

- Keep a method specific to one field in that domain. Add a skills folder there when the first method is ready.
- Put methods useful across fields in skills/. Keep one copy and link to it.
- Keep study-specific rules with the study.

Use agents/ for roles, workflows/ for ordered steps, templates/ for blank forms and evaluations/ for examples with known answers. Reserve core/ for reusable implementation code and docs/ for public guides.

[Preview or send one role brief](docs/role-delivery.md). One-worker text dispatch is available below.

## Check access first

Open the trusted parent project with its managed Codex HTTP proxy enabled. From tstack, run `python3 -B core/deliver.py --check`. REACHABLE confirms the configured tags are present. This check sends no prompt. A plain Terminal without the managed proxy will stop. Never bypass a permission denial. The client fixes the destination and routes. A loopback host policy alone allows broader access than this client uses.

## Send an assignment to the local supervisor

From the tstack folder, preview a brief with the command below. Add `--send` after `handoff.py` to contact the configured supervisor through the existing tunnel. Use approved non-sensitive text only.

```sh
python3 -B core/handoff.py <<'JSON'
{"goal":"Summarize attendance","output":"One sentence","checks":"Include both day labels and counts","inputs":"Monday 18, Tuesday 23","limits":"Use supplied counts only"}
JSON
```

READY returns a proposed plan. BLOCKED identifies an unmet requirement. Neither runs a worker. Output includes the submitted text, so keep records local. To run the two synthetic examples and separate local review, use `python3 -B core/check_handoff.py`.


## 3.3 · Delegate one assignment

Use the same five fields as intake. Give the local lead one goal, the required output, checks, approved inputs and limits. The [pstack swarm brief](https://github.com/cursor/plugins/blob/main/pstack/skills/swarm/SKILL.md) informs the self-contained assignment. Start with one worker. The Mac permits only the configured writer, coder and analyst. Configure their Ollama tags under the specialists key in the local models.json. Each gets the worker instructions.

```sh
python3 -B core/dispatch.py --send <<'JSON'
{"goal":"Explain the change in visits","inputs":"Monday 10 visits, Tuesday 15 visits","output":"Calculation and one sentence","checks":"Show both numbers and the direction","limits":"Text only, no outside sources"}
JSON
```

Only use approved, non-sensitive text. Without --send the dispatcher blocks the request before inference. With it, the Python runner calls intake, selection, worker, fresh local review and supervisor inspection in order. The first attempt takes at most five local calls. Writers and coders receive the assignment and the lead's directions. Analysts receive the original assignment without the lead's free-form brief. A candidate never grants tool access. Output includes the assignment, brief, response and decisions. Keep transcripts local.

REVIEWED_DRAFT means the worker, reviewer and supervisor agree. It does not verify files or execute generated code. ISSUES and BLOCKED require attention. Invalid replies and connection failures stop the invocation. No cross-worker delegation or fallback.

Run offline tests with `python3 -B -m unittest discover -s core`. The optional live check `python3 -B core/check_dispatch.py` uses five fictional assignments and separately audits stopped requests.

## 3.4 · Check a saved result

The Mac assigns version 1 to the worker result. The reviewer receives the answer and its supporting check. Each response carries a binding to the assignment ID, version and preceding records. Keep the full JSON output together. Save approved material only, outside this repository.

```sh
python3 -B core/evidence.py /path/to/saved-dispatch.json
```

This offline command checks consistency and prints the recorded outcome. A stale review, an edited result or missing evidence fails the check. A request blocked before dispatch has no result to check. A consistent record can still contain a factual error. The fingerprints are not signatures.

## 3.5 · Correct a draft

Give the worker a clear output and specify which checks belong in evidence. The local supervisor sends repairable issues back to the same specialist. For analysts, send the original assignment and version. On retries add a fixed request to recompute. Keep prior drafts, routing advice and review notes out of that request. Writers and coders receive detailed feedback. Run `python3 -B core/check_independent.py` to test analyst retries with two planted errors. Its output includes the worker messages. Keep it local. A fresh reviewer sees the new draft and check without the previous verdict. The supervisor inspects each review. Follow `previous` in the output to inspect earlier versions.

Allow up to two revisions by default. Each costs up to three more local calls, for eleven total. Pass `--revisions 0` to stop after the first review or `--revisions 1` to allow one correction. Stop on a block, unresolved disagreement, repeated result with identical evidence, repeated defect wording or exhausted budget. Inspect `stop_reason` when present.

Run `python3 -B core/check_repair.py` for two live local assignments. The second deliberately changes a supporting calculation before review. Keep the printed records local.

## 3.6 · Verify a file before delivery

Keep the local verdict at REVIEWED_DRAFT. Require a separate VERIFIED_FILES receipt before claiming the requested files passed. Use a trusted directory and an operator-written check file. Never take paths or acceptance criteria from model output. Check the source figures independently before binding the approved record with `evidence.digest(record)`.

```sh
python3 -B core/verify_files.py record.json spec.json output-directory
python3 -B core/verify_files.py record.json spec.json output-directory --receipt saved-receipt.json
```

Save successful JSON output separately as the receipt. Recheck it immediately before delivery. A nonzero exit blocks delivery. Check every required file in one specification. Keep records and results outside Git.

```json
{
  "record_digest": "<digest of independently checked record>",
  "files": {
    "note.md": "Exact approved text",
    "counts.xlsx": {"Counts": {"A1": 2, "B1": 3, "C1": {"formula": "=B1-A1", "value": 1}}}
  }
}
```

Use exact UTF-8 text for .txt and .md. For .xlsx use a Python environment with openpyxl in read-only mode. List every sheet in order and all required cells. Require both the formula and its saved value for calculated cells. Supply independently computed values. The checker does not recalculate arbitrary formulas or assess appearance. Other formats, linked files and files over 8 MiB are blocked. Receipts detect changes and do not authenticate the operator.

For the fictional regression, run the inventory.mjs fixture in evaluations in a disposable directory with Node and @oai/artifact-tool, once normally and once with --wrong. Run `python3 -B core/check_files.py record.json book wrong` with a reviewed record for the exact assignment in that test.

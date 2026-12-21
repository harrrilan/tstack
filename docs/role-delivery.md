# 3.1 · How the Mac delivers role instructions

[Poteto's pstack](https://github.com/cursor/plugins/blob/main/pstack/skills/poteto-mode/SKILL.md) starts a worker by directing it to its instructions. See also [worker.md](https://github.com/cursor/plugins/blob/main/pstack/skills/poteto-mode/worker.md). In tstack the Mac reads the file for the worker. Each request starts with those instructions, followed by the task. No file access is granted to the model.

| Role | Inputs loaded by core/deliver.py |
|---|---|
| primary-supervisor | AGENTS.md, primary-supervisor.md and orchestration rules. Preview only. |
| local-supervisor | local-supervisor.md and orchestration rules |
| worker | worker.md |
| reviewer | reviewer.md |

Each local role receives the same short access restrictions. Only the supervisor gets the full coordination procedure. Source bibliographies and Markdown links are not followed. No automatic skill loading or previous conversation is included. Model assignments come from the sibling tstack-runtime/config/models.json. Each call is a fresh [Ollama chat request](https://docs.ollama.com/api/chat) over the existing loopback tunnel. No cloud fallback.

## What the dispatcher adds

The role file sets standing instructions. [Dispatch](../core/dispatch.py) adds the assignment and version to the worker request. Writers and coders receive the supervisor's brief and, on revision, the previous draft and feedback. Analysts receive the original assignment and version alone on their first attempt. A retry adds a fixed instruction to recompute. The supervisor's brief remains in the audit record and is visible to the reviewer.

The reviewer sees the current answer and supporting check in a fresh request. The supervisor sees the review before deciding. A local approval covers the draft. Run the [separate file checks](../README.md#36--verify-a-file-before-delivery) for deliverables.

## Preview and test

From the tstack folder, preview the actual instructions without contacting a model.

```sh
python3 -B core/deliver.py worker
```

Send only a reviewed, non-sensitive brief. Review the role files before use. Run inside the trusted project sandbox with its managed loopback proxy. Confirm `python3 -B core/deliver.py --check` succeeds first. No direct connection fallback is available.

```sh
printf '%s' 'Version 1. Return the uppercase form of elm and report your check.' | python3 -B core/deliver.py worker --send
```

Run the offline tests, then optionally the seven-call live test using fictional labels.

```sh
python3 -B -m unittest discover -s core
python3 -B core/check_roles.py
```

The live test requests a supervisor brief, sends a separately prepared task to a worker, and asks a reviewer to assess correct and incorrect answers. It changes two temporary worker instructions, then sends the six results to a fresh local evaluator. The test prints replies. Keep transcripts outside the repository. The evaluator uses the same model as the worker. Passing this small test does not establish general reliability or autonomous dispatch.

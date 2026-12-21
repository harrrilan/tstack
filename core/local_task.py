"""One foreground text assignment for the project-local Mac launcher."""
import argparse
import json
from pathlib import Path
import sys
import tempfile

import deliver
import dispatch
import evidence


def display(text):
    return "".join(c for c in text if c.isprintable() or c in "\n\t")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()
    print("Checking the project and local model connection…", flush=True)
    status = deliver.check()
    print("Workspace protections checked. Configured model tags available:", len(status["models"]), flush=True)
    if args.check:
        returned = set()
        for role in ("worker", "local-supervisor"):
            reply = deliver.deliver(role, "Reply with the single word READY.")
            if reply["answer"].strip() != "READY":
                raise ValueError("Unexpected reply from " + role)
            returned.add(reply["model"])
            print(role, reply["model"], "READY", flush=True)
        if returned != set(status["models"]):
            raise ValueError("A configured model was not tested")
        return
    print("One local text task. No web or file access for models. No Astra review.")
    print("Use only non-sensitive text. Your request and replies will be saved locally.")
    print("Describe the task, source facts and desired output in one line. Press Return to send.")
    goal = input("Task (leave blank to quit) > ").strip()
    if not goal:
        return
    assignment = dict(goal=goal, inputs="Use the information provided in the task.",
                      output="Follow the requested format. Otherwise give a concise plain-language answer.",
                      checks="Check against the supplied information and every requested constraint. State uncertainties.",
                      limits="Text only. No external actions or outside sources. Do not claim file creation.")
    logs = deliver.ROOT.parent / "tstack-runtime/logs"
    if logs.resolve() != logs or not logs.is_dir():
        raise ValueError("Expected a local logs folder")
    folder = Path(tempfile.mkdtemp(prefix="local-", dir=logs))
    print("Local record folder:", folder.name, flush=True)
    print("The supervisor will assign the task and review the response.", flush=True)
    try:
        record = dispatch.run(assignment, authorized=True)
        if record.get("status") == "REVIEWED_DRAFT":
            evidence.verify(record)
    except Exception as exc:
        (folder / "failure.json").write_text(json.dumps({"error":type(exc).__name__}))
        raise
    with (folder / "record.json").open("x", encoding="utf-8") as f:
        json.dump(record, f, ensure_ascii=False, indent=2)
    print("\nLocal verdict:", record["status"])
    if record["status"] != "REVIEWED_DRAFT":
        reason = (record.get("stop_reason") or record.get("receipt", {}).get("reason")
                  or record.get("route", {}).get("question") or record["proposal"].get("question")
                  or "Incomplete local review")
        sys.exit(display(reason))
    print("\n" + display(record["worker"]["result"]))
    print("\nReviewer:", display(record["review"]["evidence"]))
    print("Draft only. No file or independent Astra verification.")


def entry():
    try:
        main()
    except (KeyboardInterrupt, EOFError):
        sys.exit("Stopped.")
    except Exception as exc:
        sys.exit("Stopped. " + display(str(exc)))


if __name__ == "__main__":
    entry()

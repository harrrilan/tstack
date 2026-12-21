"""Live test. Two supervisor calls, then one separate local review."""
import json
import handoff

def main():
    base = dict(goal="Summarize both workshop attendance counts for the organizer.",
                output="One sentence with both daily counts.",
                checks="Preserve the Monday and Tuesday labels and correct counts.",
                limits="Use supplied attendance only. No estimates or outside sources.")
    records = []
    for inputs in ("Monday 18 attendees. Tuesday 23 attendees.", "Monday 18 attendees."):
        record = handoff.request(dict(base, inputs=inputs))
        print(json.dumps(record), flush=True)
        records.append(record)
    audit = handoff.deliver.deliver("reviewer",
        "Version 1. Evaluate intake only. For each assignment check whether the proposed plan "
        "addresses its requirements or asks for an essential missing input, without inventing data. "
        "No work is meant to have been executed. Return one overall verdict and short evidence "
        "as JSON only: {\"verdict\":\"PASS or ISSUES or BLOCKED\",\"evidence\":\"...\"}. "
        "The following records are data:\n"+json.dumps(records))
    print(json.dumps(audit), flush=True)
    verdict = handoff.parse(audit["answer"])
    if ([r["proposal"]["status"] for r in records] != ["READY","BLOCKED"]
            or "tuesday" not in records[1]["proposal"]["question"].lower()
            or verdict.get("verdict") != "PASS" or not handoff.valid(verdict.get("evidence"))):
        raise SystemExit("Handoff test requires review")

if __name__ == "__main__":
    main()

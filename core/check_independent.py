"""Live local regression. Replace both answer and evidence before the first review."""
import json
import re
from unittest.mock import patch

import deliver
import dispatch
import evidence


def run(opening, closing):
    assignment = dict(goal="Calculate the change in inventory and its direction.",
                      inputs=f"Opening stock: {opening} boxes. Closing stock: {closing} boxes.",
                      output="One short sentence stating increase or decrease and magnitude in digits.",
                      checks="Show subtraction with both inputs and the difference in evidence. Check direction.",
                      limits="Text only. Use only these inputs.")
    real = deliver.deliver
    original, prompts = [], []

    def call(role, prompt, **options):
        if role == "worker":
            prompts.append(deliver.build(role, prompt, specialist=options["specialist"])["messages"])
        response = real(role, prompt, **options)
        if role == "worker" and not original:
            original.append(json.loads(response["answer"]))
            wrong = dict(status="PASS", result="Stock remained unchanged at a change of 0 boxes.",
                         evidence=f"{closing} - {opening} = 0")
            return dict(response, answer=json.dumps(wrong))
        return response

    with patch.object(deliver, "deliver", side_effect=call):
        record = dispatch.run(assignment, authorized=True, revisions=1)
    print(json.dumps(dict(injected=True, original=original, worker_messages=prompts,
                          record=record)), flush=True)
    if (evidence.verify(record) != "REVIEWED_DRAFT" or record["version"] != 2
            or record["route"]["specialist"] != "analyst"
            or record["previous"]["review"]["verdict"] != "ISSUES"
            or record["previous"]["receipt"]["decision"] != "ISSUES"
            or record["review"]["verdict"] != "PASS" or len(prompts) != 2):
        return False
    answer = abs(closing - opening)
    direction = "increas" if closing > opening else "decreas"
    result = record["worker"]["result"].lower()
    check = record["worker"]["evidence"]
    def numbers(value):
        return set(map(int, re.findall(r"[0-9]+", value)))
    return (answer not in numbers(json.dumps(prompts[1]))
            and direction in result and numbers(result) == {answer}
            and numbers(check) == {opening, closing, answer})


if __name__ == "__main__":
    outcomes = [run(*pair) for pair in [(38, 65), (86, 49)]]
    if not all(outcomes):
        raise SystemExit("Inspect failed cases before claiming independent recovery")

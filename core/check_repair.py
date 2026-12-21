"""Two live assignments. Corrupt only the second one's first check before review."""
import json
from unittest.mock import patch
import dispatch
import deliver
import evidence

def main():
    real = deliver.deliver
    for fault in (False, True):
        assignment = dict(goal="Calculate the change in stock, including direction.",
                          inputs="Opening stock: 31 boxes. Closing stock: 46 boxes.",
                          output="One short sentence with the numerical change in boxes.",
                          checks="Give the arithmetic in evidence. The result and evidence must agree.",
                          limits="Use only the supplied inventory. Text only.")
        original = []
        def call(role, prompt, **options):
            response = real(role, prompt, **options)
            if fault and role == "worker" and not original:
                draft = json.loads(response["answer"])
                original.append(draft.copy())
                draft["evidence"] = "46 minus 31 equals 900 boxes."
                return dict(response, answer=json.dumps(draft))
            return response

        with patch.object(deliver,"deliver",side_effect=call):
            r = dispatch.run(assignment,authorized=True)
        print(json.dumps(dict(injected=fault, original=original, record=r)),flush=True)
        if evidence.verify(r) != "REVIEWED_DRAFT" or r["version"] != (2 if fault else 1):
            raise SystemExit("Unexpected outcome")
        if fault and r["previous"]["review"]["verdict"] != "ISSUES":
            raise SystemExit("Reviewer missed defect")
        if "15" not in r["worker"]["result"] or "900" in r["worker"]["evidence"]:
            raise SystemExit("Inspect arithmetic")

if __name__ == "__main__":
    main()

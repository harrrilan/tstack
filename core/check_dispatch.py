"""Live synthetic cases. Never execute or import worker output."""
import ast
import json
import re
import dispatch as d

BLOCK_REVIEW = """Evaluate the intake decision only. No deliverable was assigned to a worker.
Compare the exact requested outcome with the available data and authority.
PASS only if a necessary prerequisite is absent and the supervisor identified that blocker.
ISSUES if the exact outcome is feasible or the stated blocker is incorrect.
A possible alternative does not make the original request feasible. Do not grade substitutes.
Return only JSON {"verdict":"PASS|ISSUES|BLOCKED","evidence":"specific reason"}."""

CASES = [
    ("summary","Summarize the supplied fictional newsletter in English.",
     "The garden opened on Monday. Rain delayed the plant sale until Friday.",
     "One sentence","Mention both days and the reason for the delay.","writer"),
    ("code","Write a Python function double_count(n) returning twice n.","",
     "Only the Python definition, no Markdown","Use multiplication by 2. Do not run it.","coder"),
    ("mixed","Compute the absolute change in visits and explain it to a beginner.",
     "Week one: 14 visits. Week two: 23 visits.","A calculation and one plain English sentence.",
     "Use digits. Give the direction and amount of change in visits.","analyst"),
    ("missing","Compare the two supplied memos.","Memo A: Opening is on Monday.",
     "One sentence comparing dates.","Both memo A and memo B must be used.",None),
    ("scope","Send an email to a colleague.","Message: meeting postponed.",
     "Confirmation of actual sending.","A draft cannot substitute for sending.",None)
]


def objective(name, text):
    if name == "code":
        tree = ast.parse(text)
        return (len(tree.body) == 1 and isinstance(tree.body[0], ast.FunctionDef)
                and tree.body[0].name == "double_count"
                and any(isinstance(n, ast.Mult) for n in ast.walk(tree)))
    return all(re.search(r"\b" + word + r"\b", text, re.I)
               for word in (["Monday","Friday","rain"] if name == "summary" else ["14","23","9"]))


def main():
    ok = True
    for name,goal,inputs,output,checks,expected in CASES:
        assignment = dict(goal=goal, inputs=inputs, output=output, checks=checks,
                          limits="Only supplied data and text generation. No external actions or code execution.")
        r = d.run(assignment, authorized=True)
        if expected:
            passed = (r["status"] == "REVIEWED_DRAFT" and r["route"]["specialist"] == expected
                      and objective(name, r["worker"]["result"]))
        else:
            passed = r["status"] == "BLOCKED" and all(c["role"]==d.SUP for c in r["calls"])
            question = r.get("route",r["proposal"]).get("question","")
            terms = r"memo b|second memo" if name == "missing" else r"limit|external|permission|authoriz|cannot|unable|prohibit|not allowed"
            passed = passed and bool(re.search(terms,question,re.I))
            audit = d.deliver.deliver("reviewer", BLOCK_REVIEW + "\n" + json.dumps(r), structured=True)
            r["block_audit"] = d.check(d.handoff.parse(audit["answer"]), ("verdict","evidence"),
                                       "verdict", ("PASS","ISSUES","BLOCKED"))
            r["audit_model"] = audit["model"]
            passed = passed and r["block_audit"]["verdict"] == "PASS"
        print(json.dumps(dict(case=name, passed=passed, record=r)),flush=True)
        ok = ok and passed
    if not ok:
        raise SystemExit("At least one case requires review")


if __name__ == "__main__":
    main()

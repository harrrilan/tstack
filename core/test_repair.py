import json
import unittest
from unittest.mock import patch
from test_dispatch import A, reply
import evidence
import dispatch


def sequence(text, issue=None):
    return [reply(status="PASS", result=text, evidence="checked "+text),
            reply(verdict="ISSUES" if issue else "PASS", evidence=issue or "matches"),
            reply(decision="ISSUES" if issue else "ACCEPT", reason=issue or "agree")]


class Repair(unittest.TestCase):
    def run_case(self, calls, **kwargs):
        intake = [reply(status="READY",steps=["work"]),reply(specialist="writer",brief="write")]
        with patch("deliver.deliver",side_effect=intake+calls) as self.send:
            r=dispatch.run(A, authorized=True, **kwargs)
        evidence.verify(r)
        return r

    def test_corrected(self):
        r=self.run_case(sequence("bad","wrong label")+sequence("fixed"))
        self.assertEqual((r["version"],r["status"]),(2,"REVIEWED_DRAFT"))
        self.assertEqual(r["previous"]["status"],"ISSUES")
        self.assertEqual(self.send.call_count,8)
        self.assertIn("wrong label",self.send.call_args_list[5].args[1])
        self.assertNotIn("wrong label",self.send.call_args_list[6].args[1])
        self.assertEqual(self.send.call_args_list[5].kwargs["specialist"],"writer")
        r["previous"]["receipt"]["reason"]="changed"
        with self.assertRaises(ValueError):
            evidence.verify(r)

    def test_evidence_only_fix(self):
        draft=sequence("same","bad evidence")
        draft[0]=reply(status="PASS",result="same",evidence="bad calculation")
        self.assertEqual(self.run_case(draft+sequence("same"))["status"],"REVIEWED_DRAFT")

    def test_analyst_retries_exclude_all_model_text(self):
        calls = [reply(status="READY", steps=["secret plan"]),
                 reply(specialist="analyst", brief="secret brief")]
        calls += sequence("secret draft", "secret answer") + sequence("other", "hint") + sequence("fixed")
        with patch("deliver.deliver", side_effect=calls) as send:
            r = dispatch.run(A, authorized=True)
        self.assertEqual(evidence.verify(r), "REVIEWED_DRAFT")
        first = json.loads(send.call_args_list[2].args[1][len(dispatch.WORK)+1:])
        self.assertEqual(first, dict(assignment=A, version=1))
        for index, version in [(5, 2), (8, 3)]:
            prompt = send.call_args_list[index].args[1]
            packet = json.loads(prompt[len(dispatch.WORK)+1:])
            self.assertEqual(set(packet), {"assignment", "version", "revision"})
            self.assertEqual(packet["assignment"], A)
            self.assertEqual(packet["version"], version)
            for hint in ("secret", "other", "hint"):
                self.assertNotIn(hint, prompt)

    def test_budget(self):
        r=self.run_case(sequence("a","x")+sequence("b","y")+sequence("c","z"))
        self.assertEqual((r["status"],r["version"],self.send.call_count),("ISSUES",3,11))
        self.assertEqual(r["stop_reason"],"Revision limit reached")
        self.assertEqual(self.run_case(sequence("a","x"), revisions=0)["version"],1)
        with self.assertRaises(ValueError):
            dispatch.run(A,authorized=True,revisions=3)

    def test_repeat(self):
        r=self.run_case(sequence("a","x")+sequence("a"))
        self.assertEqual(r["status"],"ISSUES")
        self.assertEqual(self.send.call_count,6)
        r=self.run_case(sequence("a","x")+sequence("b","X"))
        self.assertEqual(r["stop_reason"],"Repeated defect")

    def test_interruption(self):
        for fail in [ConnectionError(),reply(status="PASS",result="no evidence")]:
            r=self.run_case(sequence("a","x")+[fail])
            self.assertEqual(r["version"],1)
            self.assertEqual(r["status"],"ISSUES")
            self.assertIn("interrupted",r["stop_reason"])

    def test_blocked(self):
        chain=sequence("a","x")
        chain[1]=reply(verdict="BLOCKED",evidence="missing")
        self.assertEqual(self.run_case(chain)["status"],"BLOCKED")
        self.assertEqual(self.send.call_count,5)

import json
import unittest
from unittest.mock import patch
import dispatch as d

A = dict(goal="Write", output="Brief", checks="Use facts", inputs="test", limits="text")
def reply(**fields):
    return dict(model="fixture", answer=json.dumps(fields))

class Dispatch(unittest.TestCase):
    def setUp(self):
        p = patch("deliver.deliver")
        self.send = p.start()
        self.addCleanup(p.stop)
        self.chain = [reply(status="READY",steps=["check"]),
                      reply(specialist="writer",brief="summarize"),
                      reply(status="PASS",result="test",evidence="source"),
                      reply(verdict="PASS",evidence="matches"),
                      reply(decision="ACCEPT",reason="ok")]

    def test_no_permission(self):
        self.assertEqual(d.run(A)["status"], "BLOCKED")
        self.send.assert_not_called()

    def test_missing(self):
        self.send.return_value=reply(status="BLOCKED",question="Which date?")
        self.assertEqual(d.run(A, authorized=True)["status"],"BLOCKED")
        self.assertEqual(self.send.call_count,1)

    def test_bad_route(self):
        for obj in [reply(specialist="shell",brief="go"),reply(specialist="writer",brief="go",run=True)]:
            self.send.reset_mock()
            self.send.side_effect=self.chain[:1]+[obj]
            with self.assertRaises(ValueError):
                d.run(A, authorized=True)
            self.assertEqual(self.send.call_count,2)

    def test_handoff(self):
        self.send.side_effect=self.chain
        r=d.run(A, authorized=True)
        self.assertEqual(r["status"],"REVIEWED_DRAFT")
        self.assertEqual([c.args[0] for c in self.send.call_args_list],
                         [d.SUP,d.SUP,"worker","reviewer",d.SUP])
        for c in self.send.call_args_list[2:]:
            self.assertIn(json.dumps(A), c.args[1])
        self.assertEqual(self.send.call_args_list[2].kwargs["specialist"],"writer")
        self.assertIn('"candidate": "test"',self.send.call_args_list[-1].args[1])
        self.assertNotIn('"worker_status"', self.send.call_args_list[3].args[1])

    def test_disagreement(self):
        self.chain[3]=reply(verdict="ISSUES",evidence="missing")
        self.send.side_effect=self.chain
        self.assertEqual(d.run(A, authorized=True)["status"],"ISSUES")

    def test_specialist_restriction(self):
        with patch("deliver.read_text",return_value='{"specialists":{"coder":"test"}}'):
            for role,name in [("reviewer","coder"),("worker","shell")]:
                with self.assertRaises(ValueError):
                    d.deliver.build(role,"go",specialist=name)

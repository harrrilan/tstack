import json
import unittest
from unittest.mock import patch

import handoff as h

SAMPLE = dict(goal="Summarize", output="One line", checks="Use the date",
              inputs="June 1", limits="Use only the supplied information")


class Handoff(unittest.TestCase):
    @patch("handoff.deliver.deliver")
    def test_one_call_no_dispatch(self, send):
        for reply in [dict(status="READY", steps=["Check the date"]),
                      dict(status="BLOCKED", question="Which date?")]:
            send.reset_mock()
            send.return_value = dict(model="fixture", answer=json.dumps(reply))
            assignment = dict(SAMPLE, inputs="" if "question" in reply else SAMPLE["inputs"])
            r = h.request(assignment)
            self.assertEqual(r["assignment"], assignment)
            self.assertEqual(r["proposal"], reply)
            send.assert_called_once_with("local-supervisor", h.brief(assignment))

    @patch("handoff.deliver.deliver")
    def test_invalid_never_sent(self, send):
        for change in [dict(goal=" "), dict(output=False), dict(inputs="米"*2500),
                       dict(tools=True), dict(limits=None)]:
            with self.assertRaises(ValueError):
                h.request(dict(SAMPLE, **change))
        send.assert_not_called()

    def test_invalid_proposal(self):
        for raw in ['{"status":"DONE"}', '{"status":"READY","steps":[]}',
                    '{"status":"BLOCKED","question":" "}', 'null', 'plain text',
                    '{"status":"READY","steps":["a"],"tools":true}',
                    '{"status":"READY","status":"BLOCKED","question":"why?"}']:
            with self.assertRaises(ValueError):
                h.validate(raw)

    @patch("handoff.deliver.deliver", side_effect=ConnectionError)
    def test_no_fallback(self, send):
        with self.assertRaises(ConnectionError):
            h.request(SAMPLE)
        self.assertEqual(send.call_count,1)

from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

import dispatch
import evidence
from test_dispatch import A, reply
from verify_files import check


class Files(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name).resolve()
        self.path = self.root / "draft.txt"
        self.path.write_text("sample")
        chain = [reply(status="READY", steps=["work"]), reply(specialist="writer", brief="write"),
                 reply(status="PASS", result="sample", evidence="source"),
                 reply(verdict="PASS", evidence="checked"), reply(decision="ACCEPT", reason="ok")]
        with patch("deliver.deliver", side_effect=chain):
            self.r = dispatch.run(A, authorized=True)
        self.spec = dict(record_digest=evidence.digest(self.r), files={"draft.txt":"sample"})

    def test_recheck(self):
        receipt = check(self.r, self.spec, self.root)
        self.assertEqual(receipt["status"], "VERIFIED_FILES")
        self.assertEqual(check(self.r, self.spec, self.root, receipt), receipt)
        receipt["files"]["draft.txt"] = "other"
        self.assertEqual(check(self.r, self.spec, self.root, receipt)["status"], "BLOCKED")

    def test_incomplete(self):
        (self.root/"link.txt").symlink_to(self.path)
        for files in ({}, {"draft.txt":"wrong"}, {"draft.txt":"sample","absent.md":"x"},
                      {"../draft.txt":"sample"}, {"link.txt":"sample"}):
            self.assertEqual(check(self.r,dict(self.spec,files=files),self.root)["status"], "BLOCKED")

    def test_stale(self):
        self.assertEqual(check(self.r,dict(self.spec,record_digest="old"),self.root)["status"], "BLOCKED")
        self.r["worker"]["result"]="changed"
        self.spec["record_digest"]=evidence.digest(self.r)
        self.assertEqual(check(self.r,self.spec,self.root)["status"], "BLOCKED")

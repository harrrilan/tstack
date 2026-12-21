import unittest
from copy import deepcopy
import json
from unittest.mock import patch
import dispatch
import evidence
from test_dispatch import A, reply


def sample():
    with patch('deliver.deliver', side_effect=[
        reply(status='READY',steps=['write']),
        reply(specialist='writer',brief='summarize'),
        reply(status='PASS',result='test',evidence='source'),
        reply(verdict='PASS',evidence='matches'),
        reply(decision='ACCEPT',reason='ok')]) as mock:
        row = dispatch.run(A, authorized=True)
        review = mock.call_args_list[3].args[1]
        assert '"worker_check": "source"' in review and 'worker_status' not in review
        return row


class Evidence(unittest.TestCase):
    def test_roundtrip(self):
        r=sample()
        self.assertEqual(evidence.verify(json.loads(json.dumps(r))), 'REVIEWED_DRAFT')
        for key in evidence.STAGES:
            self.assertEqual(r[key]['binding']['assignment_id'],r['id'])

    def test_swapped_records(self):
        a,b=sample(),sample()
        for key in evidence.STAGES:
            with self.subTest(key=key),self.assertRaises(ValueError):
                evidence.verify(dict(a,**{key:b[key]}))

    def test_stale_version(self):
        r=sample()
        with self.assertRaises(ValueError):
            evidence.verify(dict(r,version=2))

    def test_changed_content(self):
        a=sample()
        for key,field in [('assignment','inputs'),('worker','result'),('worker','evidence'),
                          ('review','evidence'),('receipt','reason'),('route','brief')]:
            r=deepcopy(a)
            r[key][field]='different'
            with self.subTest(key=key,field=field),self.assertRaises(ValueError):
                evidence.verify(r)

    def test_partial_or_relabelled(self):
        a=sample()
        for patch_data in [dict(worker={}),dict(status='COMPLETE'),dict(calls=[])]:
            with self.assertRaises(ValueError):
                evidence.verify(dict(a,**patch_data))

    def test_missing_evidence(self):
        for x in ['', '  ', None]:
            with self.assertRaises(ValueError):
                evidence.link(sample(),'worker',dict(status='PASS',result='text',evidence=x))

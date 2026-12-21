"""Mac-side links for one text candidate. Detect stale records, not malicious edits."""
import argparse
import hashlib
import json
from pathlib import Path
import re
import sys

from handoff import unique, valid

MAX_REVISIONS = 2
STAGES = {
    'worker': ('status', ('PASS','ISSUES','BLOCKED'), ('result','evidence')),
    'review': ('verdict', ('PASS','ISSUES','BLOCKED'), ('evidence',)),
    'receipt': ('decision', ('ACCEPT','ISSUES','BLOCKED'), ('reason',))
}


def digest(value):
    data = json.dumps(value, sort_keys=True, ensure_ascii=False, separators=(',', ':'))
    return hashlib.sha256(data.encode()).hexdigest()


def link(record, stage, reply):
    """Bind the actual model reply to its request, never accept model-supplied IDs."""
    key, allowed, fields = STAGES[stage]
    if (set(reply) != {key, *fields} or reply[key] not in allowed
            or not all(valid(reply[f]) for f in fields)):
        raise ValueError("Missing or malformed " + stage + " evidence")
    prior = ['id', 'version', 'assignment', 'proposal', 'route']
    index = list(STAGES).index(stage)
    prior.extend(list(STAGES)[:index])
    payload = {k:record[k] for k in prior}
    if record['version'] > 1:
        payload['previous'] = digest(record['previous'])
    payload['calls'] = record['calls'][:3 * record['version'] + index]
    return dict(reply, binding=dict(assignment_id=record['id'], version=record['version'],
                                   digest=digest([stage, payload, reply])))


def outcome(record):
    votes = (record['worker']['status'], record['review']['verdict'], record['receipt']['decision'])
    if votes == ('PASS','PASS','ACCEPT'):
        return 'REVIEWED_DRAFT'
    return 'BLOCKED' if 'BLOCKED' in votes else 'ISSUES'


def verify(record):
    if not isinstance(record, dict):
        raise ValueError('Expected a result record')
    try:
        if (type(record['version']) is not int or record['version'] < 1
                or not re.fullmatch('[0-9a-f]{32}',record['id'])):
            raise ValueError('Invalid assignment ID or version')
        version = record['version']
        if version > MAX_REVISIONS + 1 or (version == 1 and 'previous' in record):
            raise ValueError('Invalid revision chain')
        if version > 1:
            old = record['previous']
            if (old['version'] != version - 1 or verify(old) != 'ISSUES'
                    or old['receipt']['decision'] != 'ISSUES'
                    or old['calls'] != record['calls'][:-3]
                    or any(old[k] != record[k] for k in ('id','assignment','proposal','route'))
                    or old['calls'][2]['model'] != record['calls'][-3]['model']):
                raise ValueError('Revision differs from authorized assignment')
        stages = ['intake','delegate'] + ['produce','evaluate','receive'] * version
        if [c['stage'] for c in record['calls']] != stages:
            raise ValueError('Incomplete call history')
        if record['model'] != record['calls'][0]['model']:
            raise ValueError('Wrong supervisor')
        for stage in STAGES:
            reply = record[stage].copy()
            binding = reply.pop('binding')
            if binding != link(record, stage, reply)['binding']:
                raise ValueError('Stale or mismatched ' + stage)
        if outcome(record) != record['status']:
            raise ValueError('Incorrect overall status')
    except (KeyError, TypeError, AttributeError, IndexError) as exc:
        raise ValueError('Incomplete result record') from exc
    return record['status']


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('record', type=Path)
    try:
        record = json.loads(parser.parse_args().record.read_text(), object_pairs_hook=unique)
        status = verify(record)
        print('Links intact:', record['id'], 'v'+str(record['version']), status)
    except (OSError, ValueError, RecursionError) as exc:
        sys.exit('Cannot verify: '+str(exc))

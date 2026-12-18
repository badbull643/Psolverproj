"""Inventory consistency and integrity of the implementation being compared."""
import csv
import hashlib
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
CAT = ROOT / 'v212_self_application/docs/CP19_FEATURE_RECONCILIATION.tsv'


def rows(path):
    with path.open() as f:
        return list(csv.DictReader(f, delimiter='\t'))


def check():
    features = rows(HERE/'features.tsv')
    ids = {r['id'] for r in features}
    required = {r['id'] for r in rows(CAT)}
    if len(required) != 43 or not required <= ids or len(ids) != len(features):
        raise ValueError('Missing or duplicate capability')
    for r in features:
        if not all(r.values()) or r['scope'] not in {'archive','control','partial','experiment'}:
            raise ValueError(r)
    pins = json.loads((HERE/'pins.json').read_text())
    for path, digest in pins.items():
        if hashlib.sha256((ROOT/path).read_bytes()).hexdigest() != digest:
            raise ValueError('Control changed. Keep baseline and document comparison for '+path)
    print(len(features), 'capabilities,',len(pins),'pinned files verified')


if __name__ == '__main__':
    check()

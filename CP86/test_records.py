import hashlib
import json
import unittest
from bridge import HERE


class Records(unittest.TestCase):
    def test_record_integrity(self):
        for file, digest in [
            ('results.jsonl','7a7c579211febf84b90fdab3a3f4e087813e4c6f42f4b5350c53d8b5bbce6916'),
            ('sequence_results.jsonl','b5e1dfa001317982a20c39383dddcd9eb59805b44a267a7a8790c3f4512e4052')]:
            self.assertEqual(hashlib.sha256((HERE/file).read_bytes()).hexdigest(),digest)

    def test_use_and_fallback(self):
        data = list(map(json.loads,(HERE/'results.jsonl').read_text().splitlines()))
        self.assertEqual(len(data),54)
        primary = {r['arm']:r for r in data if r['n']==4 and r['cap']==720}
        gen = primary['generated3']
        self.assertTrue(any('nand' in str(event[3]) for event in gen['trace']))
        self.assertEqual(sum(bool(m) for t,m,r in gen['rows']),128)
        self.assertEqual(sum(r[0][0]!=g[0][0] for (_,_,r),(_,_,g) in
                             zip(gen['rows'],primary['global']['rows'])),39)
        seq = list(map(json.loads,(HERE/'sequence_results.jsonl').read_text().splitlines()))
        self.assertEqual(len(seq),21)
        for seed in (0,85,185):
            arms = {r['arm']:r for r in seq if r['seed']==seed}
            self.assertFalse(arms['generated']['trace'])
            self.assertEqual(arms['generated']['rows'],arms['revised']['rows'])

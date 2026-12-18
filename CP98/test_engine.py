"""Run with python3 -m unittest -v CP98.test_engine from the repository root."""
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

from psolver import ROOT, Workspace, lab
from CP98.core import credit

DEMO = ROOT/'CP88/demo.json'


class Integration(unittest.TestCase):
    def test_resume(self):
        with tempfile.TemporaryDirectory() as tmp:
            def cli(*args):
                return subprocess.check_output([sys.executable,ROOT/'psolver.py',*args],cwd=tmp)
            setup = (DEMO,'--learning','shared','--horizon','150')
            cli(*setup,'--save','full')
            cli(*setup,'--steps','8','--save','part')
            cli('--state','part','--save','resumed')
            self.assertEqual((Path(tmp)/'full').read_bytes(),(Path(tmp)/'resumed').read_bytes())

    def test_reject_tampering(self):
        w = Workspace(learning='shared')
        w.enqueue(json.loads(DEMO.read_text())[1])
        w.step()
        a = lab.Arena()
        root = a.unpack(w.save())
        model = root.args[-1]
        altered = a.call('cp98',*model.args[:-1],a.atom(None))
        with self.assertRaisesRegex(ValueError,'replay mismatch'):
            Workspace.restore(a.pack(a.call(root.op,*root.args[:-1],altered)))

    def test_learning_and_isolation(self):
        jobs = json.loads(DEMO.read_text())
        for mode in ('shared','isolated','frozen'):
            w = Workspace(learning=mode,horizon=150)
            for job in jobs*3:
                w.enqueue(job)
            seen = set()
            while w.queue:
                e = w.step()
                seen.add(e['kind'])
            report = w.learning.report()
            self.assertEqual(len(seen),8)
            self.assertEqual(set(report),seen if mode=='isolated' else {'*'})
            if mode=='frozen':
                self.assertEqual(report['*']['updates'],[])
            if mode=='shared':
                self.assertGreater(report['*']['activity']['proposals'],0)
                self.assertGreater(report['*']['activity']['policy_changes'],0)
                self.assertEqual(Workspace.restore(w.save()).save(),w.save())

    def test_credit(self):
        a = lab.Arena()
        records = [([dict(index=i) for i in range(3)],[1,0,0])]
        self.assertEqual(credit(records,a.atom('index')),(4,4))
        self.assertEqual(credit(records,a.atom(0)),(2,4))

    def test_permutation_and_no_untried_feedback(self):
        w = Workspace(learning='shared')
        b = w.learning.begin('integer')
        items = [w.a.atom(i) for i in range(80)]
        order,handle = b.menu(items)
        self.assertEqual(sorted(order),list(range(80)))
        self.assertEqual(order[64:],list(range(64,80)))
        b.attempt(handle,0,True,1)
        b.finish('integer',True)
        self.assertEqual(sum(s['trials'] for s in b.individual.values()),1)
        self.assertFalse(b.records)

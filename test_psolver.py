import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from psolver import Workspace, ROOT, finite, lab, conversion

DEMO = ROOT/'CP88/demo.json'
ROWS = json.loads(DEMO.read_text())


def drain(w):
    out = []
    while w.queue:
        out.append(w.step())
    return out


class Integration(unittest.TestCase):
    def test_open_question_resume_transfer(self):
        with patch.object(finite, 'load_c1', side_effect=AssertionError):
            w = Workspace()
            w.enqueue(ROWS[0])
            self.assertEqual(w.step()['status'], 'waiting')
            self.assertEqual(w.step()['status'], 'continue')
            w = Workspace.restore(json.loads(json.dumps(w.save())))
            child, parent = drain(w)
            self.assertEqual(child['metrics']['previous_tests'], 96)
            self.assertEqual(child['metrics']['tests'], 77)
            self.assertEqual(parent['metrics']['ambiguity'], 0)
            self.assertEqual(list(w.predict(1, ROWS[0]['tables'][::-1])), [1, 0])
            w.enqueue(ROWS[0])
            repeat, = drain(w)
            self.assertEqual(repeat['status'], 'verified')
            self.assertEqual(repeat['metrics']['initial'], 1)
            self.assertEqual(len(w.session.events), 2)

    def test_restore_across_processes(self):
        with tempfile.TemporaryDirectory() as tmp:
            def cli(*args):
                return subprocess.check_output([sys.executable, ROOT/'psolver.py', *args], cwd=tmp)
            cli(DEMO, '--save', 'whole')
            cli(DEMO, '--steps', '8', '--save', 'partial')
            cli('--state', 'partial', '--save', 'restored')
            self.assertEqual((Path(tmp)/'whole').read_bytes(), (Path(tmp)/'restored').read_bytes())

    def test_proof_reuse_and_rejection(self):
        w = Workspace()
        w.enqueue(ROWS[3])
        w.enqueue(conversion.rename(ROWS[3], dict(a='x', b='y', c='z')))
        first, second = drain(w)
        self.assertTrue(second['metrics']['reused'])
        cert = first['answer']
        cert['proof']['steps'][0][0] = 77
        with self.assertRaises(ValueError):
            conversion.check(ROWS[3], cert)
        wire = w.save()
        for node in wire['nodes']:
            if node[1] == ['str', 'proved']:
                node[1][1] = 'invalid'
        with self.assertRaisesRegex(ValueError, 'replay mismatch'):
            Workspace.restore(wire)

    def test_stops_without_evidence(self):
        w = Workspace()
        f = [[0]]
        w.enqueue(dict(kind='panel', tables=[f, f], labels=[1, 0], questions=1, slices=1))
        w.enqueue(dict(kind='equality', start='x', goal='z', rules=[['x','y']]))
        events = drain(w)
        self.assertEqual([x['status'] for x in events], ['waiting','miss','miss','ambiguous'])
        self.assertEqual(events[-1]['metrics']['ambiguity'], 1)

    def test_controls(self):
        for arm in finite.ARMS:
            w = Workspace(arm)
            w.enqueue(ROWS[6])
            w.enqueue(ROWS[6])
            first, second = drain(w)
            self.assertEqual(first['answer'], second['answer'])
            self.assertEqual(second['metrics'].get('via_answer', 0), int(arm != 'reset'))
        for arm in ('fifo', 'plain', 'shared', 'rules', 'policy', 'both'):
            w = Workspace(numeric=arm)
            w.enqueue(dict(ROWS[1], cap=5000))
            event = w.step()
            self.assertEqual(event['status'], 'verified')
            self.assertEqual('reflection_work' in event['metrics'], arm in ('policy','both'))

    def test_repeated_jobs_have_independent_cursors(self):
        w = Workspace('reset')
        for _ in range(2):
            w.enqueue(dict(ROWS[6], slice=2))
            events = drain(w)
            self.assertEqual([e['status'] for e in events], ['continue', 'verified'])
            self.assertEqual(events[1]['metrics']['previous_tests'], 2)

    def test_import(self):
        w = Workspace(prior=json.loads((ROOT/'CP88/lab/continuous_state.json').read_text()))
        self.assertEqual(len(w.session.events), 120)
        w.enqueue(ROWS[6])
        self.assertEqual(w.step()['status'], 'verified')
        self.assertEqual(len(Workspace.restore(w.save()).session.events), 121)

    def test_mixed(self):
        w = Workspace()
        for row in ROWS:
            w.enqueue(row)
        out = drain(w)
        self.assertEqual(out[2]['status'], 'conjecture')
        self.assertEqual(out[2]['answer'], (8,9,10))
        self.assertTrue(out[4]['answer']['conflicts'])
        lab.audit(ROWS[5], out[5]['answer'])
        self.assertGreater(out[-1]['metrics']['counts']['macro_attempts'], 0)
        self.assertEqual(out[-1]['metrics']['counts']['reused_solution'], 0)
        self.assertEqual(out[-1]['status'], 'verified')


if __name__ == '__main__':
    unittest.main()

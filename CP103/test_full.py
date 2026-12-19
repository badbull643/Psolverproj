import json
import unittest
from copy import deepcopy

from full_engine import FullEngine, ROOT, supported
from CP103.run import workload


class Integration(unittest.TestCase):
    def test_gate(self):
        def outcome(work,grade='ok'):
            return dict(work={'x':work},grades={'x':[grade]},panel=0)
        a,b = outcome(10),outcome(8)
        self.assertTrue(supported(a,b,b,a)[0])
        self.assertFalse(supported(a,b,b,b)[0])
        self.assertFalse(supported(a,b,outcome(1,'miss'),a)[0])
        self.assertTrue(supported(outcome(3,'miss'),b,b,outcome(3,'miss'))[0])

    def test_branch_restore(self):
        engine = FullEngine()
        jobs = [j for block in workload('original') for j,_ in block if j['kind']=='fit']
        list(engine.batch(jobs[:16]))
        self.assertIsNotNone(engine.pending)
        state = json.loads(json.dumps(engine.save()))
        restored = FullEngine.restore(state)
        self.assertEqual(list(engine.batch(jobs[16:24])),list(restored.batch(jobs[16:24])))
        self.assertEqual(engine.save(),restored.save())
        self.assertGreater(engine.report()['interventions'],0)
        self.assertEqual(len(engine.log[0]['forecast']),len(engine.models))
        self.assertEqual(engine.log[1]['phase'],'validate')

    def test_controls(self):
        e = FullEngine()
        e.enqueue(json.loads((ROOT/'CP88/demo.json').read_text())[4])
        with self.assertRaises(ValueError):
            e.save()
        e.step()
        state = e.save()
        for k in ('receipt','model'):
            edited = deepcopy(state)
            edited[k] = 'invalid'
            with self.assertRaises(ValueError):
                FullEngine.restore(edited)


if __name__=='__main__':
    unittest.main()

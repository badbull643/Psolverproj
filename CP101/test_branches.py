import json
import unittest
from copy import deepcopy

from CP101.discover import fit, select, predict, lab, load, HERE, ORDERS101
from CP101.run import Workspace, workload, run, check_inputs
from CP101.branches import Meter, clone, opposite, delta


class Trajectories(unittest.TestCase):
    def test_intervention(self):
        w = Workspace(learning='predictive',horizon=294)
        data = [job for block in workload('original') for job,_ in block if job['kind']=='fit']
        for job in data[:24]:
            w.enqueue(job)
        while not w.learning.predictions:
            w.step()
        saved = w.save()
        prior = w.learning.predictions[-1]
        twin = clone(w)
        alt = opposite(w,'fit')
        self.assertEqual(twin.save(),saved)
        self.assertNotEqual(prior['deployed'],alt.learning.predictions[-1]['deployed'])
        self.assertIs(alt.learning.pending['fit'][2],alt.learning.predictions[-1])
        self.assertIsNot(w.learning.local.banks['fit'],alt.learning.local.banks['fit'])
        self.assertIsNot(w.learning.search.rng,alt.learning.search.rng)
        while alt.queue:
            alt.step()
        self.assertEqual(saved,w.save())
        while w.queue:
            self.assertEqual(w.step(),twin.step())
        self.assertEqual(twin.save(),w.save())
        self.assertNotEqual(alt.learning.log,w.learning.log)
        w.enqueue(data[24])
        w.step()
        with self.assertRaises(ValueError):
            opposite(w,'fit')

    def test_same_path(self):
        w = Workspace(learning='predictive',horizon=294)
        blocks = workload('original')
        run(w,blocks[:2])
        twin = clone(w)
        a,b = Meter(w),Meter(twin)
        self.assertEqual(run(a,blocks[2:4]),run(b,blocks[2:4]))
        self.assertFalse(delta(a.read(),b.read()))
        self.assertEqual(w.save(),twin.save())

    def test_missing_submission(self):
        w = Workspace(learning='predictive')
        twin = clone(w)
        job = dict(kind='compare',left=['f',1],right=['f',2])
        w.enqueue(job)
        w.step()
        with self.assertRaisesRegex(ValueError,'mismatched'):
            check_inputs(w,twin)
        twin.enqueue(job)
        twin.step()
        check_inputs(w,twin)

    def test_anonymous_effects(self):
        a = lab.Arena()
        rows = [dict(early={'anonymous':i},later={'unknown':-i},base='hidden') for i in range(-4,5)]
        m,_,_ = select(a,rows,rows)
        self.assertEqual(predict(a,m,[{'anonymous':2},{}]),{'unknown':[-1,0]})
        corrupted = deepcopy(rows)
        for r in corrupted:
            r['base'] = 'unavailable'
        self.assertEqual(fit(a,rows),fit(a,corrupted))
        for r in corrupted:
            r['later']['unknown'] *= -1
        self.assertFalse(select(a,rows,corrupted)[0])

    def test_reports(self):
        for name in ORDERS101:
            ref = json.loads((HERE.parent/'CP100'/('live_'+name+'.json')).read_text())
            data = json.loads((HERE/(name+'.json')).read_text())
            self.assertEqual(data['events'],ref['events'])
            for r,control in zip(load(name),load('memory_'+name),strict=True):
                self.assertEqual(r['early'],control['early'])
                self.assertEqual(r['step'],control['step'])
                self.assertEqual(sum(map(len,control['alt'].values())),49)
                self.assertEqual(sum(map(len,control['base'].values())),49)
                self.assertEqual(sum(map(len,r['alt'].values())),49)
                self.assertEqual({r['incumbent'],r['candidate']},{r['live'],r['alternative']})
                self.assertNotEqual(r['live'],r['alternative'])
                for k in r['base']:
                    self.assertEqual(len(r['base'][k]),len(r['alt'][k]))
        a = lab.Arena()
        models = json.loads((HERE/'model.json').read_text())['models']
        forecast = predict(a,models,[r['early'] for r in load('remix')])
        self.assertEqual(forecast,json.loads((HERE/'forecasts.json').read_text()))

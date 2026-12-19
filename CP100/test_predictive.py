import json
import unittest
from unittest.mock import patch
from pathlib import Path

from CP98.run import Workspace, tasks
from CP100.evaluator import dominance, Search, BATCH


class EvaluatorTests(unittest.TestCase):
    def test_ambiguous_feedback(self):
        search = Search(Workspace().a)
        rows = ({'x':2},{'x':3})
        for delta in ((1,-4),(-2,5),(0,0)):
            search.learn(rows,dominance(*delta))
        self.assertEqual(search.count,0)
        self.assertEqual(search.predict(rows),0)
        for c,s,y in ((1,0,1),(0,-2,-1),(-1,-2,-1),(0,3,1)):
            self.assertEqual(dominance(c,s),y)

    def test_learn_either_direction(self):
        rows = ({'unrelated':1,'anonymous':7},{'unrelated':1,'anonymous':2})
        for target in (-1,1):
            search = Search(Workspace().a)
            search.learn(rows,target)
            self.assertEqual(search.predict(rows),target)
            self.assertEqual(search.predict(rows[::-1]),-target)

    def test_delayed_replay(self):
        w = Workspace(learning='predictive',horizon=150)
        for job,_,_ in tasks():
            if job['kind']=='fit':
                w.enqueue(job)
            if len(w.queue)==20:
                break
        while w.queue and not w.learning.predictions:
            w.step()
        first = w.learning.predictions[0]
        self.assertEqual(first['examples'],0)
        self.assertEqual(first['future'],[])
        self.assertEqual(first['deployed'],first['left'])
        while len(first['future'])<BATCH-1:
            w.step()
            self.assertNotIn('target',first)
            self.assertEqual(w.learning.search.count,0)
        twin = Workspace.restore(json.loads(json.dumps(w.save())))
        while w.queue:
            self.assertEqual(w.step(),twin.step())
        self.assertEqual(len(first['future']),BATCH)
        self.assertGreater(w.learning.search.count,0)
        self.assertEqual(w.save(),twin.save())
        first['prediction'] = 1
        with self.assertRaisesRegex(ValueError,'checkpoint replay mismatch'):
            Workspace.restore(w.save())

    def test_live_choices_independent_of_cp99_winner(self):
        w = Workspace(learning='predictive',horizon=150)
        for job,_,_ in tasks():
            if job['kind']=='fit':
                w.enqueue(job)
            if len(w.queue)==20:
                break
        twin = Workspace.restore(w.save())
        while w.queue:
            actual = w.step()
            with patch('CP99.router.Match.winner',lambda m:m.right):
                other = twin.step()
            self.assertEqual(actual,other)
        self.assertTrue(any(not r['cp99'] for r in w.learning.predictions))
        self.assertTrue(all(r['cp99'] for r in twin.learning.predictions))

    def test_reports(self):
        here = Path(__file__).resolve().parent
        prior = json.loads((here.parent/'CP99/audit.json').read_text())
        for mode in ('audit','live'):
            for order in ('original','shuffle','remix'):
                data = json.loads((here/(mode+'_'+order+'.json')).read_text())
                predictions = data['predictions']
                for r in predictions:
                    count = sum(1 for p in predictions if p.get('target') and p['end']<=r['step'])
                    self.assertEqual(count,r['examples'])
                    self.assertEqual('target' in r,len(r['future'])==BATCH)
                    if mode=='live':
                        self.assertEqual(r['deployed']==r['right'],r['prediction']>0)
                if mode=='audit' and order in prior:
                    steps = {p['step']:p for p in predictions if p['cp99']}
                    self.assertEqual(len(steps),len(prior[order]['windows']))
                    for r in prior[order]['windows']:
                        p = steps[r['step']]
                        self.assertEqual(p['deployed'],r['promoted'])
                        if r['n']==BATCH:
                            self.assertEqual((p['coverage'],p['saving']),(r['coverage'],r['saving']))

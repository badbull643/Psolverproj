import json
import unittest

from CP102.diagnose import contrast, load, HERE, ORDERS101
from CP102.run import Workspace, workload, cases, check_inputs
from CP102.refine import strongest, split
from CP102.intervene import GROUPS, groups, transplant
from CP101.branches import clone, opposite


class Interventions(unittest.TestCase):
    def test_state_isolation(self):
        w = Workspace(learning='predictive',horizon=294)
        jobs = [x for b in workload('original') for x,_ in b if x['kind']=='fit']
        for x in jobs[:12]:
            w.enqueue(x)
        while not w.learning.predictions:
            w.step()
        other = opposite(w,'fit')
        while w.queue:
            w.step()
        while other.queue:
            other.step()
        check_inputs(w,other)
        before,after = w.save(),other.save()
        hybrid = transplant(w,other,GROUPS['routing'])
        self.assertIsNot(hybrid.learning.pending,other.learning.pending)
        self.assertIsNot(hybrid.learning.local,w.learning.local)
        self.assertEqual(hybrid.learning.log,other.learning.log)
        for _,_,row in hybrid.learning.pending.values():
            self.assertTrue(any(row is p for p in hybrid.learning.predictions))
        for x in jobs[12:18]:
            hybrid.enqueue(x)
        while hybrid.queue:
            hybrid.step()
        self.assertEqual(before,w.save())
        self.assertEqual(after,other.save())
        self.assertEqual(groups(w,clone(w)),{})

    def test_unpaired(self):
        w = Workspace(learning='predictive')
        other = clone(w)
        other.enqueue(dict(kind='compare',left=1,right=2))
        with self.assertRaises(ValueError):
            transplant(w,other,())
        with self.assertRaises(ValueError):
            groups(w,Workspace(learning='predictive'))

    def test_unnamed_causes(self):
        def result(*xs):
            return dict(grades={'x':list(xs)},panel=0)
        left,right = result('ok','miss','miss'),result('miss','ok','miss')
        case = dict(kind='x',step=0,base=left,alt=right,swaps={
            'opaque':dict(forward=right,reverse=left),
            'one_way':dict(forward=right,reverse=right),
            'other':dict(forward=left,reverse=result('ok','miss','ok'))})
        result = contrast(case)
        self.assertEqual(result['outcomes']['x/1']['delta'],-1)
        self.assertEqual(result['outcomes']['x/2']['delta'],1)
        for row in result['outcomes'].values():
            self.assertEqual(row['paired'],['opaque'])
            self.assertEqual(row['forward_only'],['one_way'])
            self.assertEqual(row['reverse_only'],['other'])
        self.assertEqual(result['components']['other']['side_effects'],['x/3'])

    def test_selection(self):
        data = dict(components={'x':{},'y':{}},outcomes={'a':dict(paired=['y'],forward_only=['x'],reverse_only=[])})
        self.assertEqual(strongest(data),'y')
        w = Workspace(learning='predictive')
        other = clone(w)
        other.learning.search.polarity = -1
        other.learning.search.count = 3
        parts = {k:(a,b) for k,a,b in split('evaluator',w,other)}
        self.assertEqual(parts['expression'][0].learning.search.polarity,-1)
        self.assertEqual(parts['expression'][0].learning.search.count,0)
        self.assertEqual(parts['experience'][0].learning.search.polarity,1)
        self.assertEqual(parts['experience'][0].learning.search.count,3)
        self.assertEqual(w.learning.search.count,0)

    def test_refinement(self):
        names = [order+'_'+str(cases(order)[0]['step']) for order in ORDERS101]
        for name in names+['remix_151']:
            data = json.loads((HERE/('detail_'+name+'.json')).read_text())
            parent = json.loads((HERE/(name+'.json')).read_text())
            self.assertEqual(strongest(contrast(parent)),data['parent'])
            self.assertTrue(data['parts'])
            for k,p in data['parts'].items():
                report = contrast(dict(parent,swaps={k:p['measures']}))
                self.assertEqual(report['components'][k],p['effects'])
                self.assertEqual(sorted(p['paired']),sorted(t for t,r in report['outcomes'].items() if r['paired']))

    def test_reports(self):
        data = load()
        self.assertEqual(json.loads((HERE/'effects.json').read_text()),data)
        for order in ORDERS101:
            for r in cases(order):
                name = order+'_'+str(r['step'])
                case = json.loads((HERE/(name+'.json')).read_text())
                self.assertEqual(case['whole'],[case['alt']['events'],case['base']['events']])
                for swap in case['swaps'].values():
                    for arm in ('forward','reverse'):
                        self.assertEqual(sum(map(len,swap[arm]['grades'].values())),49)

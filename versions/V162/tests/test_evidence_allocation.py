"""V162 interval composition, proof integrity, resource and policy checks."""
import copy,json,random,unittest
from pathlib import Path
from psolve import evidence_allocation as E,costed_bounds as C,recursive_bounds as D,bound_composition as B
from v157_experiment import runtime
ROOT=Path('runs/v162_development')
def read(label):return json.loads((ROOT/(label+'.json')).read_text())
def exact(n,es):return max(m.bit_count() for m in range(1<<n) if not any(e&m==e for e in es))
class EvidenceTests(unittest.TestCase):
    def test_finite_interval_exhaustive(self):
        for seed in range(8):
            n=7;rng=random.Random(seed)
            es=B.normalized(n,((1<<i)|(1<<j) for i in range(n) for j in range(i+1,n) if rng.random()<.4))
            c=E.Controller(runtime(),D.Budget(search_nodes=40,quantum=16),C.Cost(10000),E.Policy(initial_nodes=4))
            cert=D.drain(c.optimize(tuple(range(n)),es,40));q=E.verify(n,es,cert)
            self.assertLessEqual(q['lower'],exact(n,es));self.assertGreaterEqual(q['upper'],exact(n,es))
            self.assertTrue(q['exact']);self.assertLessEqual(c.paid(),10000);self.assertEqual(c.reserve,0)
    def test_zero_budget_and_no_search(self):
        for cap in (0,1,300):
            c=E.Controller(runtime(),D.Budget(search_nodes=0,table_entries=0),C.Cost(cap))
            cert=D.drain(c.optimize(tuple(range(4)),(3,12),0));v=E.verify(4,(3,12),cert)
            self.assertLessEqual(v['lower'],2);self.assertGreaterEqual(v['upper'],2);self.assertLessEqual(c.paid(),cap)
            if cap==0:self.assertEqual((v['lower'],v['upper']),(0,4))
    def test_binding_and_infeasible_witness(self):
        z=read('grid6');c=z['certificate'];es=c['nodes'][c['root']]['edges'];n=z['ground']
        self.assertTrue(E.verify(n,es,c)['exact'])
        evil=copy.deepcopy(c);evil['witness']['mask']=(1<<n)-1;evil['witness']['lower']=n
        with self.assertRaises(ValueError):E.verify(n,es,evil)
        evil=copy.deepcopy(c);evil['witness']['binding']['digest']='fake'
        with self.assertRaises(ValueError):E.verify(n,es,evil)
        evil=copy.deepcopy(c);evil['witness']['lower']+=1
        with self.assertRaises(ValueError):E.verify(n,es,evil)
        with self.assertRaises(ValueError):E.verify(n,es[1:],c)
    def test_forged_checkpoint_even_with_rehashed_name(self):
        z=read('cap3');cert=copy.deepcopy(z['certificate'])
        n=z['ground'];p=cert['nodes'][cert['root']];es=p['edges']
        p['result']['upper']-=1
        new=D.named({k:v for k,v in p.items() if k!='name'})
        cert['nodes'][new['name']]=new;cert['root']=new['name']
        with self.assertRaises(ValueError):E.verify(n,es,cert)
    def test_grid_witness_and_cover_only_shared_population(self):
        for label in ('grid6','grid7'):
            z=read(label);cert=z['certificate'];root=cert['nodes'][cert['root']]
            self.assertEqual(root['limit'],0);self.assertTrue(z['verified']['exact'])
            events=z['stats']['events']
            self.assertTrue(any(e['event']=='witness_batch' and e['gain']>0 for e in events))
            self.assertTrue(any(e['event']=='branch_deferred' for e in events))
            self.assertTrue(any(e['event']=='checkpoint' for e in events))
            pop=read(label+'_population')['events']
            ids={e['id'] for e in pop}
            self.assertTrue(all(e['task'] in ids for e in events if 'task' in e))
            self.assertLess(z['stats']['usage']['search_nodes'],3000)
    def test_proof_needed_and_retained_search(self):
        z=read('cap3')
        events=z['stats']['events']
        root=z['certificate']['nodes'][z['certificate']['root']]
        self.assertGreater(root['limit'],0);self.assertTrue(z['verified']['exact'])
        last=[e for e in events if e['event']=='checkpoint'][-1]
        quanta=[e['work'] for e in events if e['event']=='branch_quantum' and e['task']==last['branch']]
        self.assertGreater(len(quanta),3);self.assertGreater(max(quanta),min(quanta))
        self.assertEqual(sum(quanta),z['verified']['replay']['replay_nodes'])
    def test_release_redundant_hold_under_tight_budget(self):
        z=read('grid7');cert=z['certificate'];es=cert['nodes'][cert['root']]['edges']
        c=E.Controller(runtime(),D.Budget(search_nodes=3000,local_limit=1000),C.Cost(192000))
        g=tuple((i,j) for i in range(7) for j in range(7))
        cert=D.drain(c.optimize(g,es,3000));q=E.verify(len(g),es,cert)
        self.assertEqual((q['lower'],q['upper']),(14,14))
        self.assertTrue(any(e.get('reason')=='redundant_replay_hold' for e in c.events))
        self.assertLessEqual(c.paid(),192000);self.assertEqual(c.reserve,0)
        self.assertEqual(cert['nodes'][cert['root']]['limit'],0)
    def test_accounting_and_controls(self):
        for label in ('grid6','grid7','cap3','interval29','coupled35','random160','random161','random162'):
            z=read(label);s=z['stats'];u=s['usage']
            self.assertEqual(s['paid'],C.metrics(u,s['verification'],s['cost']['node_weight'])+
                             u.get('root_greedy_offers',0)+u.get('root_witness_checks',0))
            self.assertLessEqual(s['paid'],s['cost']['work_cap'])
        self.assertFalse(read('random162')['verified']['exact'])
if __name__=='__main__':unittest.main()

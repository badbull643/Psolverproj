"""V157 admission, live task guards and recorded independent stress replays."""
import json,unittest,hashlib
from pathlib import Path
from psolve import proof_first as PF,terms as T,reasoning as R,compose_agenda as A,budget_naming as B,task_population as Q,lane_tasks as L
from v156_stress import source,independent_lines
from v157_experiment import ROOT,runtime,cube

def read(n):return json.loads((ROOT/(n+'.json')).read_text())
class ProofFirstTests(unittest.TestCase):
    def test_probe_exact_literal_boundary(self):
        N=T.param('N');s,x=map(T.var,('s','x'));g=T.integers(1,N)
        t=T.maximum(s,T.subsets(g),T.card(s),T.forall(x,s,x>0))
        a,c=PF.probe(t,{'N':12},600000)
        self.assertEqual((a.state,a.table_rows),('trainable',4096))
        self.assertEqual(len(B.Agenda([c],B.Registry()).tables[0]),4096)
        a,c=PF.probe(t,{'N':13},600000)
        self.assertEqual((a.state,a.table_rows),('proof_only',8192))
        with self.assertRaisesRegex(A.Unsupported,'literal training cap'):B.Agenda([c],B.Registry())
        self.assertEqual(PF.probe(source(),{'N':5},600000)[0].state,'unsupported')
    def test_variant_grammar_bounded_and_generic(self):
        N,K=T.param('N'),T.param('K');s,x=map(T.var,('s','x'));g=T.integers(1,N)
        t=T.maximum(s,T.subsets(g),T.card(s),T.forall(x,s,x>K))
        env={'N':3,'K':-2,'unused':10}
        got=[dict(x) for x in PF.variants(t,env,radius=3,cap=4)]
        self.assertEqual(got,[env,{'N':3,'K':-1,'unused':10},{'N':2,'K':-2,'unused':10},{'N':3,'K':0,'unused':10}])
        with self.assertRaises(ValueError):PF.variants(t,env,radius=0)
    def test_unrepresented_is_not_infeasibility(self):
        r=runtime(variant_cap=1)
        s=r.request(source(),{'N':3})
        self.assertEqual(s.advance(0),'bounded_unrepresented')
        self.assertIsNone(s.proof);self.assertEqual(s.spent,0);self.assertFalse(r.scopes)
    def test_live_reject_and_resume(self):
        r=runtime(arms=('primitive',));t=cube('drift')
        c=A.context(t,{'dimension':2},r.limits['assignment_cap'])
        common=('collect_rows','rows',('not_ordered_test','row_test'))
        def expr(ix):return ('forall_family',('image_rows',common,('image_index',ix,'coordinate')),('exists_element',('not_element_test','member')))
        ids=[]
        for ix in ('first','indices'):
            i=r.pop.submit(L.proof_descriptor(L.sources([c]),expr(ix)));r.pop.step(i);r.adopt(i,ix=='first');ids.append(i)
        s=r.request(t,{'dimension':4})
        self.assertEqual(s.advance(0,0),'transfer_cutoff')
        self.assertFalse(s.attempts)
        self.assertEqual(s.advance(0,1),'transfer_cutoff')
        self.assertFalse(s.attempts[0]['accepted'])
        self.assertEqual(s.attempts[0]['origin'],ids[0])
        neg=s.attempts[0]['proof']
        with self.assertRaises(ValueError):r.adopt(neg)
        self.assertEqual(s.advance(0,2),'represented')
        self.assertTrue(s.attempts[1]['accepted']);self.assertEqual(s.spent,0)
        self.assertTrue(A.verify(r.checked(s.proof)[1]))
        for dep,env in ((neg,{'dimension':4}),(s.proof,{'dimension':3})):
            i=r.pop.submit(Q.descriptor('optimize',t,env,options={'limit':100,'quantum':100},deps=(dep,)))
            r.pop.step(i);self.assertEqual(r.pop.records[i].status,'failed')
        again=r.request(t,{'dimension':4})
        self.assertEqual(again.advance(0,2),'represented')
        self.assertEqual(again.proof,s.proof)
        self.assertFalse(again.attempts[-1]['paid'])
    def test_live_direct_retains_scope(self):
        r=runtime(arms=('primitive',),stage_trials=512,context_trials=1024)
        s=r.request(cube('independent'),{'dimension':2})
        self.assertEqual(s.advance(1),'trial_cutoff')
        scope=next(iter(r.scopes.values()))
        self.assertEqual(s.advance(512),'represented')
        self.assertIs(scope,next(iter(r.scopes.values())))
        self.assertEqual(s.spent,scope.spent);self.assertEqual(s.attempts,[])
        self.assertTrue(A.verify(r.checked(s.proof)[1]))
    def test_recorded_cap_transfer_and_optimizer(self):
        a,b=read('cold_cap3'),read('warm_cap4')
        self.assertEqual(a['session']['spent'],1536)
        self.assertEqual(a['first_cutoff'],'trial_cutoff')
        self.assertTrue(a['retained_scope'])
        self.assertEqual(b['session']['spent'],0)
        c3,c4=read('cold_cap3_certificate'),read('warm_cap4_certificate')
        self.assertEqual(c3['program'],c4['program'])
        for d,c in ((3,c3),(4,c4)):
            self.assertTrue(A.verify(c))
            self.assertEqual(R.decode(c['candidate_rows']),frozenset(independent_lines(d)[1]))
        self.assertTrue(a['solve']['retained'])
        self.assertEqual([(p['spent'],p['status']) for p in a['solve']['phases']],[(1024,'pending'),(3000,'done')])
        self.assertEqual((a['solve']['solve']['lower'],a['solve']['solve']['upper']),(9,13))
        self.assertEqual(read('repeat_cap4')['session']['proof'],b['session']['proof'])
        self.assertFalse(read('repeat_cap4')['session']['attempts'][0]['paid'])
    def test_recorded_heldout_and_parity(self):
        self.assertTrue(read('control_direct')['same_steps'])
        self.assertTrue(read('control_direct')['same_certificate'])
        self.assertEqual(read('cross_source_only')['session']['spent'],0)
        for n in ('direct_cube3','warm_cube4','cold_dom4','cross_source_only','rejected_then_checked'):
            z=read(n);c=read(n+'_certificate')
            self.assertTrue(A.verify(c))
            sol=z['solve']['solve'];truth=z['independent_exact']
            self.assertEqual((sol['lower'],sol['upper']),(truth,truth))
            t=R.decode(c['source'])
            self.assertTrue(T.fast(t.args[-1])({**c['parameters'],t.args[0].args[0]:R.decode(sol['witness'])}))
        a=read('rejected_then_checked')['session']['attempts']
        self.assertEqual([r['accepted'] for r in a],[False,True])
        self.assertEqual(read('unsupported_cap5')['session']['status'],'unsupported')
    def test_protocol_unchanged(self):
        for line in (ROOT/'protocol_freeze.txt').read_text().splitlines():
            d,p=line.split()
            self.assertEqual(hashlib.sha256(Path(p).read_bytes()).hexdigest(),d)

if __name__=='__main__':unittest.main()

"""V135 paired policy credit and joint obligation controls."""
import copy,json,unittest
from dataclasses import replace
from psolve import joint_learning as J,action_learning as W,agenda as A,strategy as Q,terms as T,reasoning as R,proofopt as P,synthesis as Y
from test_action_learning import g0,core
from test_agenda import FAST
from strategy_experiment import task
from joint_experiment import new

class JointLearningTests(unittest.TestCase):
    def setUp(self):
        self.g=g0()
        self.tr=tuple(task('named_chain',p) for p in ('J1','J2'))
        self.lineage=W.fit_profile(self.g,W.observations(W.train(self.tr,self.g,FAST),'context'),'context',3,1)
    def runmode(self,t,mode,lim=FAST):
        h=W.apply(self.g,J.profile(self.g,self.lineage,mode))
        r=J.measured(t,h,lim);J.evidence(t,r,h,lim,reproduce=True);return r['report']
    def test_joint_priority_coupling(self):
        a,b,c,d=map(T.var,'abcd')
        m=T.Node(A.META,'hole',0,0)
        pp=J.joint_priorities({0:a<=b,1:c<=m,2:m<=d})
        self.assertLess(pp[1],J.joint_priorities({1:c<=m})[1])
        pp=J.joint_priorities({0:a<=b,1:a<=b,2:c<=d})
        self.assertLess(pp[0],pp[2])
        pp=J.joint_priorities({0:a<=b,1:c<=d})
        self.assertEqual(pp[0],pp[1])
    def test_keys_are_renaming_invariant(self):
        for f in J.FEATURES:
            self.assertEqual(J.task_key(new('fork_named','one'),f),J.task_key(new('fork_named','two'),f))
            self.assertNotEqual(J.task_key(new('fork_named','one'),f),J.task_key(new('independent_named','two'),f))
    def test_fixed_lineage_matches_old_policy(self):
        t=task('named_chain','Jfresh')
        old=W.measured(t,W.apply(self.g,self.lineage),FAST)['report']
        r=self.runmode(t,'lineage')
        self.assertEqual(W.canonical(core(old)),W.canonical(core(r)))
    def test_abstention_unfamiliar(self):
        t=new('independent_named','Jfresh')
        p=J.profile(self.g,self.lineage,feature='coarse',routes=[(J.task_key(self.tr[0],'coarse'),'lineage')])
        self.assertEqual(J.mode_for(t,p)[0],'baseline')
        h=W.apply(self.g,p);r=J.measured(t,h,FAST);J.evidence(t,r,h,FAST,True)
        self.assertEqual(W.canonical(core(J.measured(t,self.g,FAST)['report'])),W.canonical(core(r['report'])))
    def test_open_cases_have_no_efficiency_credit(self):
        t=task('named_chain','Jopen');lim=replace(FAST,trials=1)
        b=self.runmode(t,'baseline',lim);r=self.runmode(t,'joint',lim)
        self.assertEqual(b['status'],'unresolved_budget')
        self.assertEqual(r['status'],'unresolved_budget')
        self.assertEqual(J.effect(b,r,lim),dict(win=0,loss=0,comparable=False,probe_delta=None))
    def test_loss_veto_and_support(self):
        def cell(s,l=0,n=0):return dict(win_sources=s,wins=s,losses=l,probe_delta=20,negative_proofs=n)
        table=[dict(key='a',modes={'action':cell(1),'goal':cell(2,1),'joint':cell(2,0,1)}),
               dict(key='b',modes={'lineage':cell(2),'joint':dict(cell(3),probe_delta=4)})]
        self.assertEqual(J.routes(table),[('b','joint')])
    def test_joint_search_and_fairness(self):
        t=new('fork_named','Jjoint')
        r=self.runmode(t,'joint');self.assertTrue(R.same(P.verify_bundle(r['bundle']),t.targets))
        self.assertGreater(r['stats']['action_guidance']['joint_lookups'],0)
        lim=replace(FAST,states=1)
        r=self.runmode(t,'joint',lim);self.assertIsNone(r['bundle'])
    def test_profile_validation(self):
        p=J.profile(self.g,self.lineage,'joint')
        h=W.apply(self.g,p)
        self.assertEqual(Y.Grammar.from_data(h.to_data()).to_data(),h.to_data())
        with self.assertRaises(ValueError):W.apply(self.g,dict(p,default='invalid'))
        with self.assertRaises(ValueError):W.apply(self.g,dict(p,routes=[['x','joint']]))
        with self.assertRaises(ValueError):replace(h,definitions=())
    def test_mode_controls_and_normal_synthesis(self):
        t=task('named_chain','Jsynth')
        for m in J.MODES:self.assertIsNotNone(self.runmode(t,m)['bundle'])
        h=W.apply(self.g,J.profile(self.g,self.lineage,'joint'))
        r=Y.synthesize(Y.Goal(t.context,'fact',t.targets[0]),{},h,max_depth=1)
        self.assertTrue(R.same(r.program.run(),t.targets[0]))
        prev=Q.make_policy(self.g,(),default='direct')
        comp=replace(h,adaptive_policy=Q.canonical(prev))
        z=Q.run(t,comp,prev,FAST);Q.verify_run(t,comp,prev,FAST,z,True)
        self.assertIsNotNone(z['bundle'])
    def test_policy_minimum_and_tamper(self):
        val=(task('named_chain','JV'),);d=J.descriptor(self.g,self.tr,val,FAST)
        r=J.select(d);self.assertTrue(J.verify(d,r,True))
        q=R.decode(r['query']);self.assertTrue(R.same(T.fast(q)({}),T.evaluate(q,{})))
        bad=copy.deepcopy(r);bad['tables']['coarse'][0]['modes']['action']['wins']+=1
        with self.assertRaises(ValueError):J.verify(d,bad)
        bad=copy.deepcopy(r);bad['pairs'][0]['runs']['joint']['report']['stats']['trials']+=1
        with self.assertRaises(ValueError):J.verify(d,bad,True)
        with self.assertRaises(ValueError):J.descriptor(self.g,self.tr,(self.tr[0],),FAST)

if __name__=='__main__':unittest.main()

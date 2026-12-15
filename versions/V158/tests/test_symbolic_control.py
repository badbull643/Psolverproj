import copy,unittest,time
from psolve import symbolic_control as M,compose_agenda as A,budget_naming as B,reasoning as R
from symbolic_control_experiment import frozen,library,registry,ctx
from test_compose_agenda import U,F,FIBER,ROWS
POLICY=dict(patience=2,fairness=2,min_trials=64)
class SymbolicControlTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):cls.f=frozen();cls.lib=library(cls.f)
    def c(self,encoding,N=4):return ctx(dict(encoding=encoding,parameters=dict(N=N)),self.f)
    def test_hierarchical_definition_exact_flat_alias(self):
        h=registry('hierarchical',self.lib);n=h.definitions[0]['name']
        b=h.definitions[0]['body'];self.assertEqual((b['actions'],b['primitive_actions']),(3,5))
        flat=registry('flat_always',self.lib)
        old=next(x for x in self.lib['flat'] if x['body']['output']=='goal')['name']
        self.assertEqual(h.names[n],flat.names[old])
        for e,c in ((U,self.c('directed_gap',6)),(F,self.c('cover_interval',5))):
            z=M.compress(e,h);self.assertEqual(h.expand(z),e)
            self.assertEqual(h.program(c,z),A.distill(c,e))
            self.assertTrue(A.verify(A.certificate(c,h.program(c,z))))
    def test_invalid_hierarchical_identity_forward_ref(self):
        v=copy.deepcopy(self.lib['hierarchy'][0]['fragment']);v['body']['actions']+=1
        with self.assertRaises(ValueError):M.Hierarchy(self.lib['base'],[v])
        v['name']=M.identity(v['body'])
        with self.assertRaises(ValueError):M.Hierarchy(self.lib['base'],[v])
        v=copy.deepcopy(self.lib['hierarchy'][0]['fragment'])
        v['body']['template']=R.encode(('unknown_name',('arg',0),('arg',1),('arg',2)));v['name']=M.identity(v['body'])
        with self.assertRaises(ValueError):M.Hierarchy(self.lib['base'],[v])
    def test_repeated_arg_pattern(self):
        t=('collect_family',('arg',0),('exists_other',('arg',0),('arg',1)))
        self.assertFalse(M.match(t,('collect_family','a',('exists_other','b','c')),{}))
        b={};self.assertTrue(M.match(t,('collect_family','a',('exists_other','a','c')),b));self.assertEqual(b,{0:'a',1:'c'})
    def test_symbolic_choice_fairness_and_pause(self):
        rows=[(0,True,128,0,1,0),(1,True,128,3,0,0)]
        d=M.symbolic_choice(rows,POLICY,False,99,256)
        self.assertEqual(d['selected'],1);self.assertTrue(M.verify_decision(d))
        d=M.symbolic_choice(rows,POLICY,True,99,256);self.assertEqual(d['selected'],-1)
        d=M.symbolic_choice(rows,POLICY,True,99,256,True);self.assertEqual(d['selected'],1)
        bad=dict(d,selected=0)
        with self.assertRaises(ValueError):M.verify_decision(bad)
    def test_pause_requires_all_available_lanes_tried(self):
        d=M.symbolic_choice([(0,True,128,0,1,0),(1,True,0,3,0,0)],POLICY,True,99,256)
        self.assertEqual(d['selected'],1)
    def test_primitive_fallback_independent_and_resume(self):
        c=self.c('cover_directed');f=dict(self.f,quantum=16,max_cost=7)
        factories={'primitive':lambda:B.Registry(),'hierarchical':lambda:registry('hierarchical',self.lib)}
        p=M.LivePortfolio([c],factories,f,POLICY)
        p.advance(32,force=True);a=p.lanes[0].a;t=a.trials
        self.assertEqual(p.alloc.spent,32);self.assertIsNot(a,p.lanes[1].a)
        p.advance(96,force=True)
        self.assertIs(p.lanes[0].a,a);self.assertGreaterEqual(a.trials,t)
        self.assertEqual(p.alloc.spent,sum(x.a.trials for x in p.lanes.values()))
        # Reconstruct independent primitive prefix, identical matches and count.
        plain=B.Agenda([c],max_cost=7,register_cap=f['register_cap'],agenda_cap=f['agenda_cap'])
        plain.advance(7,a.trials);self.assertEqual(plain.valid,a.valid)
        with self.assertRaises(ValueError):p.advance(1)
    def test_policy_pause_resume_without_restart(self):
        c=self.c('cover_directed');f=dict(self.f,quantum=16,max_cost=9)
        p=M.LivePortfolio([c],{'primitive':lambda:B.Registry()},f,dict(patience=1,fairness=2,min_trials=16))
        self.assertEqual(p.advance(256),'policy_pause')
        before=p.alloc.spent;lane=p.lanes[0].a
        self.assertIsNotNone(p.alloc.best)
        p.advance(before+32,force=True)
        self.assertIs(p.lanes[0].a,lane);self.assertGreater(p.alloc.spent,before)
        self.assertEqual(p.alloc.spent,lane.trials)
    def test_wall_cutoff_can_resume(self):
        c=self.c('cover_directed');f=dict(self.f,quantum=8,max_cost=6)
        p=M.LivePortfolio([c],{'primitive':lambda:B.Registry()},f,POLICY)
        self.assertEqual(p.advance(32,time.monotonic_ns()-1),'wall_cutoff');self.assertEqual(p.alloc.spent,0)
        self.assertEqual(p.advance(32,force=True),'trial_cutoff');self.assertEqual(p.alloc.spent,32)
    def test_wrong_goal_still_rejected(self):
        c=self.c('avoid_fibers');h=registry('hierarchical',self.lib)
        n=h.definitions[0]['name'];e=(n,FIBER,'smaller','member')
        with self.assertRaises(A.Unsupported):A.certificate(c,h.program(c,e))
    def test_policy_min_witness(self):
        rs=[dict(missing=0,quality=[[5,5,3]],trials=200),dict(missing=0,quality=[[5,5,3]],trials=100),dict(missing=1,quality=[[1,1,1]],trials=1)]
        self.assertEqual(M.select_policy(rs)['selected'],1)
if __name__=='__main__':unittest.main()

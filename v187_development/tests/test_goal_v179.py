import itertools,json,time,unittest
from pathlib import Path
from psolve import growth as G, goal_search as S
from psolve import terms as T, reasoning as R

class GoalDirected(unittest.TestCase):
    def test_support_exact(self):
        vals=[range(-2,3),range(-1,4),[False,True]]
        pred=lambda a: (a[0]+a[1]>1)==a[2]
        for goal in (lambda a:pred(a),lambda a:False,lambda a: a[0]==a[1] and a[2]):
            tuples=[a for a in itertools.product(*vals) if goal(a)]
            got=S.necessary_support(vals,lambda a:a,goal,lambda:None)
            self.assertEqual(got,[{a[i] for a in tuples} for i in range(3)])
    def test_support_not_cartesian_sufficient(self):
        got=S.necessary_support([[0,1],[0,1]],lambda a:a,lambda a:a[0]==a[1],lambda:None)
        self.assertEqual(got,[{0,1},{0,1}])
        self.assertNotEqual(0,1) # surviving marginals do not certify a tuple
    def test_filter_no_valid_application_removed(self):
        # Multiple rows with correlations between operand vector values.
        ps=[[('a',(0,1,2)),('b',(1,2,3)),('c',(2,0,0)),('d',(3,3,3))],
            [('e',(2,1,0)),('f',(1,0,-1)),('g',(0,2,2)),('h',(9,9,9))]]
        target=(2,2,2)
        apply=lambda vs,n:tuple(x+y for x,y in zip(*vs))
        point=lambda i,v:v==target[i]
        m=S.Meter(1000,time.monotonic()+5);m.local_end=1000
        kept=S.filter_pools(ps,3,apply,point,m,1000)
        self.assertGreater(m.count['completed_projections'],0)
        for a,b in itertools.product(*ps):
            if apply((a[1],b[1]),3)==target:
                self.assertIn(a,kept[0]);self.assertIn(b,kept[1])
        self.assertLess(len(kept[0])*len(kept[1]),16)
    def test_filter_cap_retains_candidates(self):
        ps=[[('a',(0,)),('b',(1,)),('c',(2,)),('d',(3,))]]*2
        m=S.Meter(100,time.monotonic()+5);m.local_end=100
        self.assertEqual(S.filter_pools(ps,1,lambda vs,n:tuple(x+y for x,y in zip(*vs)),lambda i,v:v==0,m,1),ps)
    def test_budget_and_replay(self):
        x,y,r=map(T.var,('x0','x1','result'))
        t=dict(kind='design',inputs=[dict(type='int',values=[-2,0,3])]*2,output='int',condition=R.encode(r==x+y))
        for policy in ('global','ordered','obligation'):
            c,s=S.search_expression(t,{},time.monotonic()+5,500,5,policy)
            self.assertTrue(G.verify_expression(c)['contract_verified'])
            self.assertLessEqual(s['paid_trials'],500)
            self.assertEqual(s['paid_trials'],sum(s.get(k,0) for k in ('forward_candidate','probe_candidate','projection_scan','projection_tuple')))
            c,s=S.search_expression(t,{},time.monotonic()+5,3,5,policy)
            self.assertIsNone(c);self.assertEqual(s['paid_trials'],3)
    def test_cut_strict_and_alternative(self):
        x,y,r=map(T.var,('x0','x1','result'))
        t=dict(kind='cut',inputs=[dict(type='int',values=[-2,0,1])]*2,output='bool',allowed_inputs=[0],
               antecedent=R.encode((x>0)&(y>0)),alternative=R.encode(x==0),conclusion=R.encode(x>=0))
        c,s=S.search_expression(t,{},time.monotonic()+5,3000,5,'obligation')
        self.assertTrue(G.verify_expression(c)['strict_extension'])
        t['alternative']=R.encode(x<0)
        c,s=S.search_expression(t,{},time.monotonic()+5,1000,5,'obligation')
        self.assertIsNone(c)

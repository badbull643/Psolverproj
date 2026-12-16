import itertools,json,time,unittest
from psolve import interface_search as I,growth as G,terms as T,reasoning as R
class Interfaces(unittest.TestCase):
    def test_exhaustive_fiber_theorem(self):
        # All 3^4 consistent A/C labelings and all 3^4 maps to three
        # interface values (including duplicate partitions). Compare every
        # possible Boolean predicate on each image.
        for labels in itertools.product(range(3),repeat=4):
            a=tuple(x==0 for x in labels);c=tuple(x!=2 for x in labels)
            obs=(a,(False,)*4,c)
            if I.global_obstruction(obs):continue
            for u in itertools.product(range(3),repeat=4):
                facts,_=I.partition([u],obs)
                possible=False
                for values in itertools.product((False,True),repeat=3):
                    l=tuple(values[x] for x in u)
                    if all(not x or y for x,y in zip(a,l)) and all(not x or y for x,y in zip(l,c)) and any(x and not y for x,y in zip(l,a)) and any(x and not y for x,y in zip(c,l)):
                        possible=True;break
                self.assertEqual(facts['status']=='feasible',possible)
                if facts['witness'] is not None:
                    i,j=facts['witness'];self.assertTrue(a[i] and not c[j] and u[i]==u[j])
    def test_global_obstruction(self):
        self.assertEqual(I.global_obstruction(((False,),(True,),(False,)))['kind'],'alternative_violation')
        self.assertEqual(I.global_obstruction(((True,),(False,),(False,)))['kind'],'antecedent_violation')
        self.assertEqual(I.global_obstruction(((False,),(False,),(True,)))['kind'],'strict_gap')
    def test_strict_obstruction_without_collision(self):
        obs=((True,False,False,False),(False,)*4,(True,True,True,False))
        f,_=I.partition([(0,1,1,2)],obs)
        self.assertEqual(f['status'],'strict_impossible')
        self.assertEqual(f['strict_deficit'],1)
    def test_transport_and_corruption(self):
        x,y=T.var('x0'),T.var('x1')
        t=dict(kind='auto_cut',inputs=[dict(type='int',values=[-2,0,1,2])]*2,
               antecedent=R.encode((x+y>1)&(x>0)),alternative=R.encode(x+y==0),
               conclusion=R.encode(x+y>=0))
        _,types,rows,obs=I.problem(t)
        f=(('op','add',('arg',0),('arg',1)),)
        q=('op','lt',('const','int',0),('arg',0))
        cert=I.make_cert(t,types,rows,obs,f,q)
        self.assertTrue(I.verify(t,cert)['strict'])
        bad=json.loads(json.dumps(cert));bad['expansion']=['const','bool',True]
        self.assertRaises(G.Invalid,I.verify,t,bad)
    def test_no_provided_interface_and_modes(self):
        x,y=T.var('x0'),T.var('x1')
        t=dict(kind='auto_cut',inputs=[dict(type='int',values=[-2,0,1,2])]*2,
               antecedent=R.encode((x>0)&(y>0)),alternative=R.encode(x==0),conclusion=R.encode(x>=0))
        for mode in I.MODES:
            r=I.solve(t,mode,5,30000)
            self.assertEqual(r['status'],'certified_cut',mode)
            self.assertLessEqual(r['paid'],30000)
        t['allowed_inputs']=[0]
        self.assertRaises(G.Invalid,I.solve,t,'direct')

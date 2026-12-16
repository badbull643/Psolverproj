import time,unittest,copy
from pathlib import Path
from psolve import base_objects as O,base_engine as B,guard_partition as G,partition_engine as V,residual_unified as U,mission_engine as E,mission as M,obligation_rules as R
ROOT=Path(__file__).resolve().parents[1]
def opts():
    return {k:E.read(ROOT/p) for k,p in [('catalogue','control/v187_templates.json'),('legacy_library','control/v191_library.json'),('library','control/v192_library.json'),('strategies','v193_library.json'),('learned','learned_library.json')]}
class Partition(unittest.TestCase):
    def test_exposed_recovery_and_tamper(self):
        for ver,i,answer in [(194,12,545),(195,9,799)]:
            d=E.read(ROOT/f'cases/v{ver}_fresh/{i:02d}.json')
            r=V.solve(d,**opts());self.assertTrue(r['verified'],r.get('reason'));self.assertEqual(r['answer'],answer)
            self.assertTrue(any(x['event']=='accepted-case-program' for x in r['case_events']))
            self.assertEqual(sum(r['work'].values()),r['total_paid'])
            self.assertEqual(V.verify(d,r['certificate'],300000,time.monotonic()+15)[0],answer)
            m=U.Meter(300000,time.monotonic()+15);a=O.Arena(m)
            w=a.unpack(r['certificate']);t,b=O.need(w,'proof',2);p,n,ps=b.args
            for bad in [B.proof(a,t,'guard-partition',p,a.atom('wrong-name'),ps), B.proof(a,t,'guard-partition',p,n,a.seq(*ps.args[:-1])),B.proof(a,t,'guard-partition',p,n,a.seq(*reversed(ps.args)))]:
                with self.assertRaises(G.Invalid):V.Checker(a,m).check(t,bad)
    def test_structural_reconstruction(self):
        d=M.normalize(dict(schema=M.SCHEMA,kind='evaluate',parameters=dict(L=-4,H=4,A=1,B=2,C=3),term='count(x,integers(L,H),not (x<A and x>B) and (x<A or x==C))'))
        m=U.Meter(300000,time.monotonic()+10);a=O.Arena(m);t=B.mission_task(a,d);x=G.scope(a,t,m)
        p=G.propose(a,x,m);leaves=G.reconstruct(a,x,p,m);self.assertGreaterEqual(len(leaves),2)
        for fake in [a.call('case/empty'),a.call('case/leaf'),a.call('case/split',x.args[-1],a.call('case/leaf'),a.call('case/leaf'))]:
            with self.assertRaises(G.Invalid):G.reconstruct(a,x,fake,m)
    def test_composition_type_and_empty(self):
        self.assertEqual(G.combine('term/count',[0,9,2]),11);self.assertEqual(G.combine('term/total',[-8,3]),-5)
        self.assertIs(G.combine('term/exists',[False,True]),True)
        self.assertEqual(G.combine('term/minimum',[4,-2]),-2);self.assertEqual(G.combine('term/maximum',[4,-2]),4)
        for k,vs in [('term/count',[-1]),('term/count',[True]),('term/total',[True]),('term/minimum',[]),('term/exists',[1])]:
            with self.assertRaises(G.Invalid):G.combine(k,vs)
if __name__=='__main__':unittest.main()

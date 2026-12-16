import itertools,json,time,unittest
from pathlib import Path
from psolve import interface_program as G,dependency_engine as V,base_engine as B,base_objects as O,mission as M,mission_engine as E,reasoning as R,residual_unified as U
ROOT=Path(__file__).resolve().parents[1]
def literal(term,**p):return M.normalize(dict(schema=M.SCHEMA,kind='evaluate',parameters=p,term=term))
def direct(d,recursive=True):
    en=V.Engine(300000,10,recursive=recursive);a=en.a;t=B.mission_task(a,d)
    model,gs=G.compile(R.decode(d['term']),d['parameters'],en.m)
    raw=a.atom(G.wire(model));g=en.checker.model(raw);task=V.subtask(a,raw,g.full)
    _,w=en.subtask(task);root=B.proof(a,t,'dependent-evaluate',raw,a.datum(gs),w)
    answer=a.value(en.checker.check(t,root));return answer,en,a.pack(root),t,root
class Interfaces(unittest.TestCase):
    def test_all_aggregate_operators(self):
        fixtures=[
          ('count', 'count(q,sequences(integers(L,H),N),q[I]!=q[J] and q[J]<q[K])'),
          ('total','total(q,sequences(integers(L,H),N),q[I]-q[K],q[I]!=q[J] and q[J]<q[K])'),
          ('minimum','minimum(q,sequences(integers(L,H),N),q[I]-q[K],q[I]!=q[J] and q[J]<q[K])'),
          ('maximum','maximum(q,sequences(integers(L,H),N),q[I]-q[K],q[I]!=q[J] and q[J]<q[K])'),
          ('exists','exists(q,sequences(integers(L,H),N),q[I]!=q[J] and q[J]<q[K])')]
        scores=[x-z for x,y,z in itertools.product(range(1,5),repeat=3) if x!=y and y<z]
        answers=[len(scores),sum(scores),min(scores),max(scores),bool(scores)]
        for (_,s),truth in zip(fixtures,answers):
            d=literal(s,L=1,H=4,N=3,I=0,J=1,K=2)
            for recursive in (True,False):
                value,en,cert,_,_=direct(d,recursive)
                self.assertEqual(type(value),type(truth));self.assertEqual(value,truth)
                self.assertEqual(V.verify(d,cert,300000,time.monotonic()+10)[0],truth)
                self.assertGreater(en.checker.interface_stats['checked_subtasks'],1)
    def test_resource_crossing_and_inherited_grounding(self):
        d=literal('count(q,permutations(integers(L,H)),q[I]<q[J] and q[K]!=v and q[M]>q[I])',L=1,H=5,I=0,J=1,K=2,M=4,v=3)
        truth=sum(q[0]<q[1] and q[2]!=3 and q[4]>q[0] for q in itertools.permutations(range(1,6)))
        v,en,c,_,_=direct(d);self.assertEqual(v,truth);self.assertGreater(en.checker.interface_stats['resource_blocks'],0)
        self.assertEqual(V.verify(d,c,300000,time.monotonic()+10)[0],truth)
        d=literal('maximum(q,subsets(integers(L,H)),card(q),forall(x,q,forall(y,q,x==y or abs(x-y)!=D)))',L=1,H=8,D=2)
        v,en,c,_,_=direct(d);self.assertEqual(v,4);self.assertEqual(V.verify(d,c,300000,time.monotonic()+10)[0],4)
    def test_wrong_model_missing_crossing_foreign_subtask(self):
        d=literal('count(q,sequences(integers(L,H),N),q[I]!=q[J] and q[J]<q[K])',L=1,H=3,N=3,I=0,J=1,K=2)
        _,en,cert,t,w=direct(d);a=en.a;_,b=O.need(w,'proof',2);raw,ground,child=b.args
        model=json.loads(raw.atom);model['edges']=[];foreign=a.atom(G.wire(model))
        with self.assertRaises(G.Invalid):V.Checker(a,en.m).check(t,B.proof(a,t,'dependent-evaluate',foreign,ground,child))
        ct,cb=O.need(child,'proof',2);lp,rp=cb.args
        bad=B.proof(a,ct,'interface-join',lp,lp)
        with self.assertRaises(G.Invalid):V.Checker(a,en.m).check(t,B.proof(a,t,'dependent-evaluate',raw,ground,bad))
    def test_zero_and_empty_optimum(self):
        d=literal('exists(q,sequences(integers(L,H),N),q[I]<q[J] and q[J]<q[I])',L=1,H=3,N=2,I=0,J=1)
        self.assertIs(direct(d)[0],False)
        d=literal('maximum(q,sequences(integers(L,H),N),q[I],q[I]<q[J] and q[J]<q[I])',L=1,H=3,N=2,I=0,J=1)
        with self.assertRaises(G.Invalid):direct(d)
if __name__=='__main__':unittest.main()

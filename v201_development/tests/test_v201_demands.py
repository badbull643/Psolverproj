import itertools,random,unittest,time,json
from psolve import demand_engine as D,demand_program as F,interface_program as I,base_engine as B,base_objects as O,mission as M,reasoning as R,program_kernel as K,residual_unified as U
def literal(s,**p):return M.normalize(dict(schema=M.SCHEMA,kind='evaluate',parameters=p,term=s))
def direct(d,bounds=True):
    en=D.Engine(300000,10,bounds=bounds);a=en.a;t=B.mission_task(a,d)
    model,gs=I.compile(R.decode(d['term']),d['parameters'],en.m);raw=a.atom(I.wire(model))
    st=F.Residual(en.checker.model(raw),en.m).initial;ct=D.make_task(a,raw,st)
    _,p=en.subtask(ct);w=B.proof(a,t,'demand-evaluate',raw,a.datum(gs),p);v=a.value(en.checker.check(t,w))
    return v,en,a.pack(w)
class Demands(unittest.TestCase):
    def test_all_kinds(self):
        cases=[('count','count(q,sequences(integers(L,H),N),q[I]!=q[J] and q[J]<q[K])'),
          ('total','total(q,sequences(integers(L,H),N),q[I]-q[K],q[I]!=q[J] and q[J]<q[K])'),
          ('minimum','minimum(q,sequences(integers(L,H),N),q[I]-q[K],q[I]!=q[J] and q[J]<q[K])'),
          ('maximum','maximum(q,sequences(integers(L,H),N),q[I]-q[K],q[I]!=q[J] and q[J]<q[K])'),
          ('exists','exists(q,sequences(integers(L,H),N),q[I]!=q[J] and q[J]<q[K])')]
        xs=[x-z for x,y,z in itertools.product(range(1,5),repeat=3) if x!=y and y<z]
        for (kind,s),truth in zip(cases,[len(xs),sum(xs),min(xs),max(xs),bool(xs)]):
            d=literal(s,L=1,H=4,N=3,I=0,J=1,K=2)
            for mode in (True,False):
                v,e,w=direct(d,mode);self.assertEqual(v,truth);self.assertIs(type(v),type(truth))
                self.assertEqual(D.verify(d,w,300000,time.monotonic()+10)[0],truth)
    def test_resource_and_product(self):
        d=literal('count(q,permutations(integers(L,H)),q[I]<q[J] and q[K]!=v and q[M]>q[I])',L=1,H=5,I=0,J=1,K=2,M=4,v=3)
        truth=sum(q[0]<q[1] and q[2]!=3 and q[4]>q[0] for q in itertools.permutations(range(1,6)))
        v,e,w=direct(d);self.assertEqual(v,truth);self.assertEqual(D.verify(d,w,300000,time.monotonic()+10)[0],truth)
        d=literal('count(q,sequences(integers(L,H),N),q[I]<q[J] and q[K]!=q[M])',L=1,H=3,N=4,I=0,J=1,K=2,M=3)
        v,e,w=direct(d);self.assertEqual(v,18);self.assertGreater(e.checker.demand_stats['B_product'],0)
    def test_ground_and_empty(self):
        d=literal('maximum(q,subsets(integers(L,H)),card(q),forall(x,q,forall(y,q,x==y or abs(x-y)!=D)))',L=1,H=8,D=2)
        self.assertEqual(direct(d)[0],4)
        d=literal('exists(q,sequences(integers(L,H),N),q[I]<q[J] and q[J]<q[I])',L=1,H=3,N=2,I=0,J=1)
        self.assertIs(direct(d)[0],False)
        d=literal('maximum(q,sequences(integers(L,H),N),q[I],q[I]<q[J] and q[J]<q[I])',L=1,H=3,N=2,I=0,J=1)
        with self.assertRaises(K.Invalid):direct(d)
    def test_tampering(self):
        d=literal('count(q,sequences(integers(L,H),N),q[I]<q[J])',L=1,H=3,N=2,I=0,J=1)
        m=U.Meter(300000,time.monotonic()+10);g,_=I.compile(R.decode(d['term']),d['parameters'],m)
        f=F.Residual(I.Model(g,m),m);rows,z=f.make(f.initial);self.assertEqual(z,3)
        self.assertEqual(f.replay(f.initial,rows),3)
        self.assertEqual(rows[-1][0],'case')
        for bad in ([*rows[:-1],['terminal']],[*rows[:-1],['case',rows[-1][1],[-1]*len(rows[-1][2])]], [*rows[:-1],['case',rows[-1][1],rows[-1][2][:-1]]]):
            with self.assertRaises(K.Invalid):f.replay(f.initial,bad)
    def test_generated_exposed_models(self):
        # Random small DEVELOPMENT relations; independent brute force, every
        # signed aggregate; resource and nonresource. Not fresh evaluation.
        rng=random.Random(201)
        for q in (0,3):
            for kind in ('count','exists','total','minimum','maximum'):
                for trial in range(9):
                    n=3;edges=[]
                    for i,j in itertools.combinations(range(n),2):
                        if rng.randrange(2):edges.append([i,j,[rng.randrange(1,8) for _ in range(3)]])
                    scores=[[rng.randint(-3,3) for _ in range(3)] if kind in ('total','minimum','maximum') else [0]*3 for _ in range(n)]
                    masks=[rng.randrange(1,8) for _ in range(n)]
                    model=dict(kind=kind,sizes=[3]*n,masks=masks,scores=scores,offset=0,resource=q,edges=edges)
                    vals=[sum(scores[i][x[i]] for i in range(n)) for x in itertools.product(range(3),repeat=n) if (not q or len(set(x))==n) and all(masks[i]>>x[i]&1 for i in range(n)) and all(rr[x[i]]>>x[j]&1 for i,j,rr in edges)]
                    truth={'count':len(vals),'exists':bool(vals),'total':sum(vals),'minimum':min(vals,default=None),'maximum':max(vals,default=None)}[kind]
                    for bound in (True,False):
                        m=U.Meter(300000,time.monotonic()+5);f=F.Residual(I.Model(model,m),m);rows,z=f.make(f.initial,bound)
                        r=F.Residual(I.Model(model,m),m);v=r.replay(r.initial,rows);self.assertEqual(z,v)
                        if truth is None:self.assertIsNone(v)
                        else:self.assertEqual(r.answer(v),truth)
if __name__=='__main__':unittest.main()

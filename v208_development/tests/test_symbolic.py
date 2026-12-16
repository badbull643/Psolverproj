"""Deterministic exact small-domain property and tamper checks."""
import itertools,random,time,json
from psolve import base_objects as O,base_engine as B,residual_unified as U,compact as Q,symbolic as Z,symbolic_fibre as F,cross_checker as C,mission as M
def run(expr,expected,kind):
    m=U.Meter(2_000_000,time.monotonic()+10);a=O.Arena(m)
    t=B.mission_task(a,M.normalize({'schema':'psolver-v185','kind':'evaluate','parameters':{},'term':expr}))
    c=C.Checker(a,m)
    if kind=='stat':
        s=Z.statistic_task(a,t,m);o=Z.order(a,s,m)
        p=B.proof(a,s,'symbolic-statistic',o);w=B.proof(a,t,'symbolic-root',p)
        assert a.value(c.check(t,w))==expected,(expr,expected,a.value(c.check(t,w)))
        try:c.check(s,B.proof(a,s,'symbolic-statistic',a.datum((0,0))))
        except B.REJECT:pass
        else:raise AssertionError('invalid order accepted')
    else:
        ts=Q.partition(a,t,m);ps=[]
        for s in ts.args:
            o=F.plan(a,s,m);p=B.proof(a,s,'compact-symbolic-fibre',o);c.check(s,p);ps.append(p)
            try:c.check(s,B.proof(a,s,'compact-symbolic-fibre',a.atom(999)))
            except B.REJECT:pass
            else:raise AssertionError('invalid coordinate accepted')
        w=B.proof(a,t,'compact-product',a.seq(*ps))
        assert a.value(c.check(t,w))==expected,(expr,expected,a.value(c.check(t,w)))
rng=random.Random(208)
for _ in range(30):
    n=rng.randrange(3,9);k=rng.randrange(1,n);bound=rng.randrange(1,n*n);mod=rng.randrange(2,8);r=rng.randrange(mod)
    xs=[q for q in itertools.combinations(range(1,n+1),k) if sum(q)<=bound]
    run(f'count(q,subsets(integers(1,{n}),{k}),total(u,q,u,True)<={bound})',len(xs),'stat')
    run(f'total(q,subsets(integers(1,{n}),{k}),total(u,q,u*u,True)-total(u,q,u,True),total(u,q,u,True)<={bound})',sum(sum(u*u-u for u in q) for q in xs),'stat')
    if xs:run(f'maximum(q,subsets(integers(1,{n}),{k}),total(u,q,u*u,True)-total(u,q,u,True),total(u,q,u,True)<={bound})',max(sum(u*u-u for u in q) for q in xs),'stat')
    run(f'count(x,integers(-45,49),x*x%{mod}=={r})',sum(x*x%mod==r for x in range(-45,50)),'fibre')
    run(f'total(q,tuples(integers(-30,37),integers(1,{n})),q[0]*q[0]+q[1],(q[0]*q[1]+2)%{mod}=={r} and q[0]*q[1]<= {bound})',sum(x*x+y for x in range(-30,38) for y in range(1,n+1) if (x*y+2)%mod==r and x*y<=bound),'fibre')
print('30 randomized cycles: exact literal comparisons and tamper rejection passed')

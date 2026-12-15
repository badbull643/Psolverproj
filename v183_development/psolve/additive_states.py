"""V176 bounded additive residual composition; no new term operations.
For finite subsets, cardinality/total/count over the selected set reduce to
per-element contributions. Group partial selections by exact totals; sum
multiplicities or keep best additive score. No domain names or answer hints.
Proof replay reconstructs all rows, transitions and witness from literal terms.
"""
import math,time
from . import terms as T, reasoning as R, projection as P
from .residual_count import simplify,static,finite,Unsupported,check
CAP=250_000;TRANS=3_000_000
def desc(t,p):return P.descriptor(t,p)
def aggregate(a,q,p,g):
    if a.op=='card' and R.same(a.args[0],q):return [1]*len(g)
    if a.op not in ('count','total') or not R.same(a.args[1],q):raise Unsupported('not additive aggregate of subset')
    var=a.args[0];name=var.args[0]
    if name==q.args[0] or name in p:raise Unsupported('binder collision')
    score=a.args[2] if a.op=='total' else T.wrap(1);cond=a.args[-1]
    out=[]
    for e in g:
        env={name:T.wrap(e)}
        v=simplify(cond,p,'_no_object',env)
        if v.op!='const' or type(v.args[0]) is not bool:raise Unsupported('nonstatic aggregate condition')
        if not v.args[0]:out.append(0);continue
        r=simplify(score,p,'_no_object',env)
        if r.op!='const' or type(r.args[0]) is not int or not 0<=r.args[0]<=100000:raise Unsupported('nonnegative integer contribution')
        out.append(r.args[0])
    return out
def compose(d,deadline=float('inf')):
    t=R.decode(d['term']);p=d['parameters']
    if desc(t,p)!=d or t.op not in ('count','maximum','minimum') or t.args[1].op!='dom_subsets':raise Unsupported('not subset additive term')
    q,dom=t.args[:2];g=finite(dom.args[0],p);n=len(g)
    if q.args[0] in p:raise Unsupported('binder collision')
    constraints=[]
    k=dom.args[1]
    if not(k.op=='const' and k.args[0] is None):
        k=static(k,p)
        if type(k) is not int or not 0<=k<=n:raise Unsupported('fixed cardinality')
        constraints.append(('eq',k,[1]*n))
    def add(u):
        if u.op=='and':
            for c in u.args:add(c)
            return
        if u.op=='const' and u.args[0] is True:return
        if u.op not in ('eq','le','lt'):raise Unsupported('comparison not additive')
        a,b=u.args
        if T.free_vars(b):raise Unsupported('not static threshold')
        lim=static(b,p)
        if type(lim) is not int or not 0<=lim<=100000:raise Unsupported('threshold scope')
        if u.op=='lt':lim-=1
        constraints.append(('eq' if u.op=='eq' else 'le',lim,aggregate(a,q,p,g)))
    add(t.args[-1])
    if not constraints or len(constraints)>8:raise Unsupported('additive constraint cap')
    weights=[c[2] for c in constraints];limits=[c[1] for c in constraints]
    score=aggregate(t.args[2],q,p,g) if t.op!='count' else None
    mode=t.op;states={tuple(0 for _ in constraints):1 if mode=='count' else (0,0)};layers=[];trans=0
    for i in range(n):
        check(deadline)
        new=dict(states)
        for k,v in states.items():
            trans+=1
            if trans>TRANS:raise Unsupported('additive transition cap')
            if trans%4096==0:check(deadline)
            key=tuple(a+w[i] for a,w in zip(k,weights))
            if any(a>b for a,b in zip(key,limits)):continue
            if mode=='count':new[key]=new.get(key,0)+v
            else:
                cand=(v[0]+score[i],v[1]|(1<<i));old=new.get(key)
                if old is None or (cand[0]>old[0] if mode=='maximum' else cand[0]<old[0]):new[key]=cand
        if len(new)>CAP:raise Unsupported('additive state cap')
        states=new;layers.append([i,len(states)])
    valid=[v for k,v in states.items() if all(op!='eq' or a==lim for a,(op,lim,w) in zip(k,constraints)) and all(a<=lim for a,lim in zip(k,limits))]
    if mode=='count':value=sum(valid);witness=None
    elif not valid:raise Unsupported('infeasible optimisation')
    else:
        value,mask=(max if mode=='maximum' else min)(valid,key=lambda v:v[0])
        w=frozenset(g[i] for i in range(n) if mask>>i&1)
        if not T.fast(t.args[-1])(dict(p,**{q.args[0]:w})) or T.fast(t.args[2])(dict(p,**{q.args[0]:w}))!=value:raise ValueError('literal witness')
        if dom.args[1].op!='const' or dom.args[1].args[0] is not None:
            if len(w)!=static(dom.args[1],p):raise ValueError('witness cardinality')
        witness=R.encode(w)
    return dict(kind='additive_residual_v1',descriptor=d,value=value,witness=witness,layers=layers,transitions=trans)
def verify(cert,deadline=float('inf')):
    if compose(cert['descriptor'],deadline)!=cert:raise ValueError('additive replay mismatch')
    return cert['value']

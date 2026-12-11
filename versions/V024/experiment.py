import json,itertools as it,time,statistics as stats
from pathlib import Path
import sympy as s
from sympy.polys.rings import ring
from sympy import QQ
R,x,y=ring('x,y',QQ); sx,sy=s.symbols('x y')
P=json.loads(Path('protocol.json').read_text()); PARAM=P['parameters']
def parse(t):return R.from_expr(s.sympify(t,locals={'x':sx,'y':sy}))
def deg(p):return max((sum(m) for m in p),default=0)
def cap(p):return deg(p)>PARAM['composition_total_degree_cap'] or len(p)>PARAM['composition_terms_cap']
def compose(p,T):return p.compose([(x,T[0]),(y,T[1])])
def sign(p):
    if not p:return 0
    for sg in (1,-1):
        if all(sg*v>0 and all(e%2==0 for e in m) for m,v in p.items()):return sg
    if all(m[1]==0 for m in p) or all(m[0]==0 for m in p):
        z=sx if all(m[1]==0 for m in p) else sy
        q=s.Poly(p.as_expr(),z,domain=QQ)
        if q.degree()%2==0 and all(multiplicity%2==0 for _,multiplicity in q.intervals()):return 1 if q.LC()>0 else -1
    return None

def monotone(h):return sign(h.diff(x))
def scalar_factor(q,qT):
    if not q or deg(q)==0:return None
    rem=qT; h=R.zero
    while rem and deg(rem)>=deg(q):
        k=deg(rem)//deg(q);qp=q**k
        if deg(qp)!=deg(rem) or qp.leading_expv()!=rem.leading_expv():return None
        c=rem.LC/qp.LC; h+=c*x**k; rem-=c*qp
    if rem and deg(rem)>0:return None
    h+=rem
    return h if h.compose(x,q)==qT else None

class Span:
    def __init__(self):self.b=[];self.kernel=[]
    def reduce(self,target):
        r=target.copy();V=R.zero
        for p,b,v in self.b:
            a=r.get(p,QQ.zero)
            if a:r-=a*b;V+=a*v
        return r,V
    def add(self,column,label):
        r,V=self.reduce(column);label-=V
        if r:
            p=r.leading_expv();c=r.LC;self.b.append((p,r/c,label/c))
        else:self.kernel.append(label)
    def obstruction(self,target,residual):
        m=residual.leading_expv();L={m:QQ.one}
        for p,b,v in reversed(self.b):
            t=sum((L.get(k,QQ.zero)*c for k,c in b.items()),QQ.zero)
            if t:L[p]=L.get(p,QQ.zero)-t
        L={k:v for k,v in L.items() if v}
        assert sum((L.get(k,QQ.zero)*c for k,c in target.items()),QQ.zero)!=0
        return [[list(k),str(v)] for k,v in sorted(L.items())]

def potential_span(T,d):
    S=Span()
    for n in range(1,d+1):
        for i in range(n+1):
            v=x**i*y**(n-i); S.add(compose(v,T)-v,v)
    return S

def try_target(S,target,law,attempts,extra=None):
    r,V=S.reduce(target);a={'law':law,'rank':len(S.b),'target':str(target)}
    if extra:a.update(extra)
    if r:
        a.update(status='exact_span_obstruction',dual=S.obstruction(target,r));attempts.append(a);return None
    a.update(status='proved',potential=str(V));attempts.append(a);return a

def product_pivot(T,q,k):
    if T[0]!=y or q!=x or k%3:return None
    F=T[1];M=F.to_dict();d=max(F.degree(x),F.degree(y),1)
    if any(M.get((i,j),0)!=M.get((j,i),0) for i in range(d+1) for j in range(d+1)):return None
    idx=next((i for i in range(1,d+1) if M.get((i,i),0)),None)
    if idx is None:return None
    lam=M[idx,idx];h=sum((M.get((j,idx),0)/lam*x**j for j in range(d+1)),R.zero);c=F.get((0,0),0)-lam*h.get((0,0),0)**2
    if F!=c+lam*h*h.compose(x,y) or monotone(h) not in (1,-1):return None
    return dict(law='known_V23_product',status='proved',h=str(h),c=str(c),scale=str(lam))

def run(T,q,k,method):
    attempts=[];g=None; qT=compose(q,T)
    def done(a):return {'status':'proved','selected':a,'attempts':attempts}
    if k:
        qt=q
        for _ in range(k):
            qt=compose(qt,T)
            if cap(qt):break
        else:g=qt-q
        if g is None:attempts.append({'law':'composition','status':'cap'})
        elif not g:return done({'law':'identity','status':'proved'})
        elif sign(g) in (1,-1):return done({'law':'signed_gap','status':'proved','gap':str(g),'sign':sign(g)})
        else:attempts.append({'law':'identity_or_signed_gap','status':'inconclusive'})
        h=scalar_factor(q,qT)
        if h is not None:
            m=monotone(h)
            if deg(h)==0 or m==1 or (m==-1 and k%2==0):return done({'law':'scalar_order','status':'proved','h':str(h),'sign':m})
        attempts.append({'law':'scalar_order','status':'inconclusive'})
    d=PARAM['potential_total_degree'] if method=='discovery' else 1
    S=potential_span(T,d)
    a=try_target(S,R.one,'constant_drift',attempts,{'degree':d})
    if a:return done(a)
    if method!='discovery':
        p=product_pivot(T,q,k) if k else None
        if p:return done(p)
        attempts.append({'law':'known_V23_product','status':'inconclusive'})
        if method=='conventional':return {'status':'unresolved','attempts':attempts}
    if not k or g is None:return {'status':'unresolved','attempts':attempts}
    if d!=PARAM['potential_total_degree']:d=PARAM['potential_total_degree'];S=potential_span(T,d)
    sf=g.sqf_part();targets=[(g,'square_gap')]
    if sf!=g and sf**2 !=g**2:targets.append((sf,'squarefree_gap'))
    for base,law in targets:
        a=try_target(S,base**2,law,attempts,{'degree':d,'base':str(base)})
        if a:return done(a)
    if method!='discovery':return {'status':'unresolved','attempts':attempts}
    H=Span()
    for j in range(1,PARAM['anchor_degree']+1):
        r,_=S.reduce(g*q**j);H.add(r,x**j)
    ker=H.kernel
    candidates=ker+[a+sg*b for a,b in it.combinations(ker,2) for sg in (1,-1)]
    a=dict(law='ordered_pairing',degree=d,anchor_degree=PARAM['anchor_degree'],quotient_rank=len(H.b),kernel=[str(h) for h in ker],status='no_nonzero_h' if not ker else 'order_unresolved')
    for h in candidates:
        if h and monotone(h) in (1,-1):
            target=g*h.compose(x,q);r,V=S.reduce(target);assert not r
            a.update(status='proved',h=str(h),potential=str(V),target=str(target),sign=monotone(h));attempts.append(a);return done(a)
    attempts.append(a);return {'status':'unresolved','attempts':attempts}

def main():
    out=[];methods=['conventional','conventional_square','discovery']
    for ci,c in enumerate(P['cases']):
        T=tuple(map(parse,c['T']));q=parse(c['q']);k=c['lag'];times={m:[] for m in methods};results={}
        for rep in range(PARAM['repetitions']):
            for m in methods[(ci+rep)%3:]+methods[:(ci+rep)%3]:
                t=time.perf_counter();r=run(T,q,k,m);times[m].append((time.perf_counter()-t)*1000)
                if m in results:assert results[m]==r
                results[m]=r
        out.append(dict(id=c['id'],results=results,ms=times));print(c['id'],[(m,results[m].get('selected',{}).get('law',results[m]['status']),round(stats.median(times[m]),2)) for m in methods],flush=True)
        Path('results.json').write_text(json.dumps(out,indent=2)+'\n')
    print('aggregate',[(m,sum(z['results'][m]['status']=='proved' for z in out),sum(stats.median(z['ms'][m]) for z in out)) for m in methods])
if __name__=='__main__':main()

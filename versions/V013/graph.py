import json,time,statistics,itertools as it
from pathlib import Path
from fractions import Fraction as F
import networkx as nx,numpy as np
from scipy.optimize import linprog
P=json.loads(Path('protocol.json').read_text())
def row(n,vs,b,kind,hub=None):
    a=[int(i in vs) for i in range(n)]
    if hub is not None:a[hub]=b
    return dict(a=a,b=b,kind=kind,vertices=list(vs),hub=hub)
def base(c):
    n=c['n'];return [row(n,[i],1,'box') for i in range(n)]+[row(n,e,1,'edge') for e in c['edges']]
def cuts(c):
    n=c['n'];g=nx.Graph();g.add_nodes_from(range(n));g.add_edges_from(c['edges']);out=[]
    for clique in sorted(tuple(sorted(v)) for v in nx.find_cliques(g) if len(v)>=3):out.append(row(n,clique,1,'clique'))
    # induced odd cycles only; nx chordless cycles, capped length
    cyc=sorted(set(tuple(sorted(v)) for v in nx.chordless_cycles(g,length_bound=P['cycle_max']) if len(v)>=5 and len(v)%2))
    for v in cyc:
        k=len(v)//2;out.append(row(n,v,k,'odd-cycle'))
        for hub in sorted(set.intersection(*(set(g.neighbors(i)) for i in v))-set(v)):out.append(row(n,v,k,'odd-wheel',hub))
    return out

def lp(c,R):
    n=c['n'];A=[r['a'] for r in R];b=[r['b'] for r in R];sol=linprog(-np.ones(n),A_ub=A,b_ub=b,bounds=(0,None),method='highs');d=dict(lp_status=int(sol.status),rows=len(R),iterations=int(sol.nit))
    if not sol.success:return dict(d,status='unknown')
    z=[F(float(v)).limit_denominator(P['denominator_cap']) for v in sol.x];w=[F(-float(v)).limit_denominator(P['denominator_cap']) for v in sol.ineqlin.marginals]
    if min(w)>=0 and all(sum(v*r['a'][i] for v,r in zip(w,R))>=1 for i in range(n)) and sum(v*r['b'] for v,r in zip(w,R))<=c['bound']:
        return dict(d,status='proved',weights=[str(v) for v in w],upper=str(sum(v*r['b'] for v,r in zip(w,R))))
    if min(z)>=0 and all(sum(v*a for v,a in zip(z,r['a']))<=r['b'] for r in R) and sum(z)>c['bound']:
        return dict(d,status='obstruction',point=[str(v) for v in z],value=str(sum(z)))
    return dict(d,status='unknown')
def solve(c,guided):
    R=base(c);ts=time.perf_counter_ns();C=cuts(c);gen=(time.perf_counter_ns()-ts)/1e6;trace=[];chosen=[];scans=0
    if not guided:R+=C;chosen=list(range(len(C)))
    while True:
        r=lp(c,R);trace.append(dict(chosen=list(chosen),**r))
        if r['status']!='obstruction' or not guided:break
        z=list(map(F,r['point']));cand=[]
        for i,cut in enumerate(C):
            if i in chosen:continue
            scans+=1;v=sum(a*x for a,x in zip(cut['a'],z))-cut['b']
            if v>0:cand.append((v,-i))
        if not cand:break
        _,ni=max(cand);i=-ni;chosen.append(i);R.append(C[i])
    return dict(status='proved' if r['status']=='proved' else 'not-certified',trace=trace,candidates=C,generated=len(C),gen_ms=gen,scans=scans,chosen=len(chosen))
def branch(c):
    n=c['n'];adj=[0]*n
    for i,j in c['edges']:adj[i]|=1<<j;adj[j]|=1<<i
    cert={0:[0,-1]}
    def f(S):
        if S in cert:return cert[S][0]
        v=max((i for i in range(n) if S>>i&1),key=lambda i:(S&adj[i]).bit_count());T=S&~(1<<v);val=max(f(T),1+f(T&~adj[v]));cert[S]=[val,v];return val
    value=f((1<<n)-1);return dict(status='proved' if value<=c['bound'] else 'refuted',value=value,nodes=len(cert),certificate={str(k):v for k,v in cert.items()})
if __name__=='__main__':
    out=[];methods={'all-cuts':lambda c:solve(c,False),'guided':lambda c:solve(c,True),'direct-branch':branch}
    for rep in range(P['reps']):
        for c in P['graphs']:
            keys=list(methods);keys=keys[rep:]+keys[:rep]
            for m in keys:
                t=time.perf_counter_ns();r=methods[m](c);out.append(dict(rep=rep,case=c['name'],method=m,ms=(time.perf_counter_ns()-t)/1e6,**r))
    Path('graph_results.json').write_text(json.dumps(out,indent=2)+'\n')
    for c in P['graphs']:
        print(c['name'],[(r['method'],r['status'],r.get('generated'),r.get('chosen'),len(r.get('trace',[])),r.get('value'),round(r['ms'],3)) for r in out if r['case']==c['name'] and r['rep']==0])
    for m in methods:
        rr=[r for r in out if r['method']==m];print(m,'total ms',sum(statistics.median(r['ms'] for r in rr if r['case']==c['name']) for c in P['graphs']),'LPs',sum(len(r.get('trace',[])) for r in rr if r['rep']==0),'selected',sum(r.get('chosen',0) for r in rr if r['rep']==0),'scans',sum(r.get('scans',0) for r in rr if r['rep']==0))

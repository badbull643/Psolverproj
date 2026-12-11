import json,sys,os,time,itertools as it,statistics
from fractions import Fraction as F
from pathlib import Path
from collections import defaultdict
BASE=Path(__file__).resolve().parent; P=json.loads((BASE/'protocol.json').read_text()); sys.path.insert(0,str(BASE/'inherited'))
os.chdir(BASE/'inherited')
from experiment import amgm
from dual import certify
from portfolio import portfolio
os.chdir(BASE)
def mul(a,b):
    out=defaultdict(F)
    for m,c in a.items():
        for v,d in b.items():out[tuple(i+j for i,j in zip(m,v))]+=c*d
    return {m:c for m,c in out.items() if c}
def transform(c,route):
    n=c['n']; a={tuple(m):F(v) for m,v in c['terms']}; e=[tuple(int(i==j) for j in range(n)) for i in range(n)]
    if route[0]=='scale':
        _,i,r=route;a={m:v*F(r)**m[i] for m,v in a.items()}
    elif route[0]=='sum':
        for _ in range(route[1]):a=mul(a,{m:F(1) for m in e})
    elif route[0]=='pair':a=mul(a,{e[i]:F(1) for i in route[1:]})
    elif route[0]=='one-plus-sum':a=mul(a,{(0,)*n:F(1),**{m:F(1) for m in e}})
    elif route[0]!='identity':raise ValueError(route)
    return dict(c,terms=[[list(m),str(v)] for m,v in sorted(a.items(),reverse=True)])
def menu(n):
    return [['scale',i,r] for i in range(n) for r in P['scale_factors']]+[['sum',k] for k in [1,2,3]]+[['pair',i,j] for i,j in it.combinations(range(n),2)]+[['one-plus-sum']]
def gap(c,pieces):
    pp=[[F(x) for x in p] for p in pieces]
    return sum(F(a)*max([F(0)]+[p[0]+sum(x*y for x,y in zip(p[1:],m)) for p in pp]) for m,a in c['terms'])
def recode(c,guided):
    a=amgm(c); trace=[dict(route=['identity'],result=a)]; dual=None
    if a['status']=='proved':return dict(status='proved',trace=trace,attempts=1,skips=0,dual=None)
    if guided:dual=certify(c)
    for route in menu(c['n']):
        d=transform(c,route)
        if dual and dual['status']=='obstruction':
            v=gap(d,dual['pieces'])
            if v<0:
                trace.append(dict(route=route,skip_gap=str(v)));continue
        a=amgm(d);trace.append(dict(route=route,result=a))
        if a['status']=='proved':break
    return dict(status='proved' if a['status']=='proved' else 'not-certified',trace=trace,attempts=sum('result' in t for t in trace),skips=sum('skip_gap' in t for t in trace),dual=dual)
if __name__=='__main__':
    out=[]; methods={'direct':portfolio,'unguided':lambda c:recode(c,False),'guided':lambda c:recode(c,True)}
    for rep in range(P['reps']):
        for c in P['polynomials']:
            keys=list(methods);keys=keys[rep:]+keys[:rep]
            for method in keys:
                t=time.perf_counter_ns();r=methods[method](c);out.append(dict(rep=rep,case=c['name'],method=method,ms=(time.perf_counter_ns()-t)/1e6,**r))
        print('rep',rep,flush=True)
    Path('polynomial_results.json').write_text(json.dumps(out,indent=2)+'\n')
    for c in P['polynomials']:
        rows=[r for r in out if r['rep']==0 and r['case']==c['name']];print(c['name'],[(r['method'],r['status'],r.get('skips'),r.get('trace',[{}])[-1].get('route'),round(r['ms'],2)) for r in rows])
    for method in methods:
        rows=[r for r in out if r['method']==method];print(method,'median-total-ms',sum(statistics.median(r['ms'] for r in rows if r['case']==c['name']) for c in P['polynomials']),'attempts',sum(r.get('attempts',0) for r in rows if r['rep']==0),'skips',sum(r.get('skips',0) for r in rows if r['rep']==0))

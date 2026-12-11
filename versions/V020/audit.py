import json, itertools as it, time, math, hashlib
from pathlib import Path
import mpmath as mp
import sympy as S
from collections import defaultdict,deque
P=Path(__file__).parent;r=json.loads((P/'results.json').read_text())
start=time.perf_counter();mp.mp.dps=50; err=mp.mpf(0)
# independent arbitrary precision quadrature, not scipy nor polynomial recurrence
for a in r['integrals']:
    c,d,p=a['c'],a['d'],a['p']; f=a['family']; k=a['kernel']
    w=lambda t:c+d*t**p if f=='inc' else c+d*(1-t**p) if f=='dec' else c+4*d*t*(1-t)
    val=mp.quad(lambda t:w(t)*(mp.sin(t)/t if t else 1) if k=='sinc' else w(t)*mp.sin(t),[0,1]); err=max(err,*[abs(val-x) for x in a['values'].values()]);assert all(abs(val-x)<mp.mpf('1e-8') for x in a['values'].values())
    expected=int(w(0)) if k=='sinc' else 0; assert expected==a['Si_coefficient']
    y=S.Symbol('y',real=True); F=S.sympify(a['primitive'],locals={'y':y}); W=S.sympify(a['width'],locals={'y':y}); assert S.expand(S.diff(F,y)-W*S.sin(y)/(y if k=='sinc' else 1)).simplify()==0

# Independent reverse search from terminal states, using explicit edge frozensets instead of masks.
# Compute representational collisions, defined as true/false pairs with identical features.
features=['degrees','degrees+sizes','complete_flag','even_flag','two_flags']
graph_audit=[]
for row in r['graph']:
    n=row['n']; es=list(it.combinations(range(n),2)); M=1<<len(es)
    def decode(g):return frozenset(e for i,e in enumerate(es) if g>>i&1)
    def deg(g):return tuple(sum(i in e for e in g) for i in range(n))
    allg=[decode(g) for g in range(M)]; terminals={g for g in allg if max(deg(g),default=0)<=1}
    seen=set(terminals);q=deque(terminals); trans=0
    while q:
        g=q.popleft()
        for b,c in g:
            for a in range(n):
                if a in (b,c):continue
                ab=tuple(sorted((a,b))); ac=tuple(sorted((a,c)))
                if ab not in g and ac not in g:
                    pred=(g-{(b,c)})|{ab,ac};trans+=1
                    if pred not in seen:seen.add(pred);q.append(pred)
    assert len(seen)==row['reachable']
    bins={f:defaultdict(lambda:[0,0]) for f in features}; bad=0
    for g in allg:
        d=deg(g); unvisited=set(range(n));comps=[]
        while unvisited:
            stack=[min(unvisited)];unvisited.remove(stack[0]); comp=set(stack)
            while stack:
                u=stack.pop()
                for e in g:
                    if u in e:
                        v=e[0] if e[1]==u else e[1]
                        if v in unvisited:unvisited.remove(v);comp.add(v);stack.append(v)
            comps.append(comp)
        complete=any(len(c)>=3 and sum(set(e)<=c for e in g)==math.comb(len(c),2) for c in comps)
        even=any(len(c)>=3 and all(d[i]%2==0 for i in c) for c in comps)
        status=int(g in seen); bad+=(status!=int(not complete and not even))
        keys=[tuple(sorted(d)),(tuple(sorted(d)),tuple(sorted(map(len,comps)))),complete,even,(complete,even)]
        for name,key in zip(features,keys):bins[name][key][status]+=1
    assert bad==0
    obs={name:{'ambiguous_cells':sum(a>0 and b>0 for a,b in dic.values()),'cross_pairs':sum(a*b for a,b in dic.values()),'minimum_errors':sum(min(a,b) for a,b in dic.values())} for name,dic in bins.items()}
    assert obs['two_flags']['cross_pairs']==0
    if row['degree_collision']:
        ex=row['degree_collision']['examples'];g1=frozenset(tuple(e) for e in ex['1']);g0=frozenset(tuple(e) for e in ex['0']);assert g1 in seen and g0 not in seen and sorted(deg(g1))==sorted(deg(g0))
    # independently follow recorded greedy witness until stuck
    if row['greedy_witness']:
        g=frozenset(tuple(e) for e in row['greedy_witness']);assert g in seen
        while True:
            moves=[]
            for a in range(n):
                nbr=[v for v in range(n) if v!=a and tuple(sorted((a,v))) in g]
                for b,c in it.combinations(nbr,2):
                    if (b,c) not in g:moves.append((a,b,c))
            if not moves:break
            a,b,c=moves[0];g=(g-{tuple(sorted((a,b))),tuple(sorted((a,c)))})|{(b,c)}
        assert max(deg(g))>1
    graph_audit.append(dict(n=n,reachable=len(seen),reverse_moves=trans,condition_errors=bad,representational_collisions=obs))
out={'integrals_checked':len(r['integrals']),'max_absolute_error':str(err),'graph':graph_audit,'seconds':time.perf_counter()-start}
(P/'audit_results.json').write_text(json.dumps(out,indent=2));print(json.dumps(out,indent=2))

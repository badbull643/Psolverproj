import json,time,itertools as it
from pathlib import Path
import sympy as sp
from experiment import exponents,Chart
ROOT=Path(__file__).resolve().parent

def strict(p):
    if p.is_zero:return False
    terms=p.as_dict(); zero=(0,)*len(p.gens); c=terms.get(zero,0)
    return bool(c and all(v*c>0 and all(i%2==0 for i in e) for e,v in terms.items()))

def solve(case):
    t=time.perf_counter_ns(); params=tuple(sp.Symbol(x) for x in case['params']); src=[Chart(c,params,0) for c in case['source']]; bad=[Chart(c,params,0) for c in case['bad']]; attempts=[]
    for d in range(1,case['max_degree']+1):
        ex=exponents(case['dim'],d); rows=[]
        for chart in src:
            ps=[chart.pull(e).as_dict() for e in ex]; keys=sorted(set().union(*(set(p) for p in ps)))
            rows.extend([[p.get(k,0) for p in ps] for k in keys])
        M=sp.Matrix(rows) if rows else sp.zeros(0,len(ex)); basis=M.nullspace(); chosen=[]; bad_witness=None
        for j,chart in enumerate(bad):
            ps=[]
            for v in basis:
                p=chart.one*0
                for e,c in zip(ex,v):
                    if c:p+=chart.pull(e)*c
                ps.append(p)
            found=next((i for i,p in enumerate(ps) if strict(p)),None)
            chosen.append(found)
            if all(not p.as_dict().get((0,)*len(params),0) for p in ps):bad_witness=j
        success=all(i is not None for i in chosen)
        status='proved' if success else 'obstructed' if bad_witness is not None else 'unknown'
        attempts.append(dict(degree=d,status=status,rank=len(ex)-len(basis),basis=[list(map(str,v)) for v in basis],chosen=chosen,bad_zero_chart=bad_witness,source_rows=len(rows)))
        if success:break
    return dict(name=case['name'],status=status,degree=d,attempts=attempts,ms=(time.perf_counter_ns()-t)/1e6)
if __name__=='__main__':
    p=json.loads((ROOT/'protocol.json').read_text()); r=[solve(c) for c in p['cases']]; (ROOT/'weak_results.json').write_text(json.dumps(r,indent=2)+'\n'); print([(x['name'],x['status'],x['degree']) for x in r]); print(sum(x['ms'] for x in r))

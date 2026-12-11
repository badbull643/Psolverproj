"""Check witness-derived lower bounds with an independent bounded set-cover recurrence."""
import json,collections,functools,time,itertools
from pathlib import Path
from audit_reference import is_sat, check_model
T=time.perf_counter();C=collections.Counter();R=json.loads(Path('results.json').read_text());Q=json.loads(Path('core_results.json').read_text());E={(r['name'],i):ev for r in R if r['rep']==0 and r['method']=='recursive_core' for i,ev in enumerate(r['events']) if ev['type']=='lemma' and ev['depth']==0}
assert len(Q)==len(E)
for q in Q:
    ev=E[q['name'],q['event']];cube=ev['cube'];A=ev['A'];edges=q['edges'];assert len(edges)==len(q['models'])
    for d,a in zip(edges,q['models']):
        check_model(A,a);assert d==sum(1<<i for i,x in enumerate(cube) if a[str(abs(x))]!=(x>0));assert d;C['models']+=1
    if q['status']!='OPTIMAL':C['capped']+=1;continue
    core=q['core'];assert set(core)<=set(cube);assert not is_sat(A+[[x] for x in core]);assert len(core)<=len(ev['core'])
    cover=[sum(1<<j for j,d in enumerate(edges) if d>>i&1) for i in range(len(cube))];cover=tuple(sorted(set(cover)-{0},key=lambda z:(-z.bit_count(),z)))
    @functools.lru_cache(None)
    def can(rem,k):
        C['cover_nodes']+=1
        if not rem:return True
        if k<=0:return False
        counts=[(v&rem).bit_count() for v in cover];mx=max(counts,default=0)
        if mx*k<rem.bit_count():return False
        # branch on a witness with the fewest covering variables
        bits=[1<<j for j in range(len(edges)) if rem>>j&1];b=min(bits,key=lambda b:sum(bool(v&b) for v in cover))
        return any(can(rem&~v,k-1) for v in cover if v&b)
    assert not can((1<<len(edges))-1,len(core)-1);assert all(any(d>>cube.index(x)&1 for x in core) for d in edges);C['optima']+=1
    C['strict_gains']+=len(core)<len(ev['core'])
C['elapsed_ms']=(time.perf_counter()-T)*1000;Path('core_audit_results.json').write_text(json.dumps(C,indent=2));print(json.dumps(C,indent=2))

"""All labelled binary tables of order 3. No reduction by isomorphism."""
from itertools import product
from collections import Counter
import json,time
from pathlib import Path
from verifier import full
def parts(maps):
    # reachability including any composition of successful moves
    X=[{i} for i in range(3)]
    for _ in range(3):
        X=[A|{f[i] for i in A for f in maps} for A in X]
    return [sorted(A) for A in X]
def run():
    counts=Counter();example=None
    for z in product(range(3),repeat=9):
        T=tuple(z[i:i+3] for i in (0,3,6))
        dist,valid=full(T)
        tiny=[p for p in valid if dist[p]<=2]
        counts['tables']+=1;counts['maps_checked']+=len(dist)
        if len(valid)>len(tiny):
            counts['map_gap']+=1
            if parts(valid)!=parts(tiny):
                counts['class_gap']+=1
                if not example:example=dict(T=T,depth_two=tiny,all_moves=valid,depths=[dist[p] for p in valid])
    return dict(counts=counts,example=example)
if __name__=='__main__':
    st=time.perf_counter_ns();r=run();print(r,'ns',time.perf_counter_ns()-st)
    Path('boundary.json').write_text(json.dumps(r,sort_keys=True)+'\n')

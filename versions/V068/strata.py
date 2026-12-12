"""Adversarial check. Deliberately designed after the small-group experiments."""
from itertools import product
from tables import table
from rank import shortest
from pathlib import Path
import json,time
def run():
    out=[]
    for r in (1,2,3):
        G=list(product(product(range(3),repeat=r),(0,1)))
        def op(a,b):
            return tuple((i+(-1)**a[1]*j)%3 for i,j in zip(a[0],b[0])),a[1]^b[1]
        T=table(G,op);a=1;C=[u for u in range(len(G)) if T[a][u]==T[u][a]]
        assert C==[0,1]
        w,c,t,v=shortest(T,C)
        assert len(w)==r
        out.append(dict(dimension=r,size=len(T),shortest=w,reads=c,trials=t,subgroups=v))
    return out
if __name__=='__main__':
    st=time.perf_counter_ns();rows=run();print(rows,'ns',time.perf_counter_ns()-st)
    Path('strata.json').write_text(json.dumps(rows,sort_keys=True)+'\n')

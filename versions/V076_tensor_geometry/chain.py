"""Post hoc test. No generator labels or feasible-table enumeration required."""
from check import feasible, hull, read
import csv, math, time
with open('predictions.csv') as f: data=list(csv.DictReader(f))
inp=read('inputs')
start=time.perf_counter()
for k in sorted(set(r['case'] for r in data)):
    X,m,Y=inp[k]
    a,b=[hull([tuple(x) for x,y in zip(X,Y) if y==w]) for w in (1,2)]
    rows=[r for r in data if r['case']==k and not r['forced']]
    coords=lambda col:[(int(r['x']),int(r['y'])) for r in sorted(rows,key=lambda r:-float(r[col]))]
    q=coords('p1')
    assert q==coords('p1_x10')
    # If later=1 then earlier=1. Reverse mixed answer possible too?
    for earlier,later in zip(q,q[1:]):
        assert not feasible(a+[earlier],b+[later])
        assert feasible(a+[later],b+[earlier])
    assert feasible(a+q,b) and feasible(a,b+q)
    print(k,q,'adjacent implications',len(q)-1,'binary queries worst case',math.ceil(math.log2(len(q)+1)))
print('seconds',time.perf_counter()-start)

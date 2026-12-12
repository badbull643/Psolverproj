from itertools import combinations
from time import perf_counter_ns as now
from pathlib import Path
from random import Random
from collections import Counter
import json
def bits(x):
    while x:
        low=x&-x;yield low.bit_length()-1;x-=low
def parity(x):return x.bit_count()&1
def write(f,a):Path(f).write_text(json.dumps(a,sort_keys=True,separators=(',',':'))+'\n')
def read(f):return json.loads(Path(f).read_text())
def span(A):
    S=[0]
    for a in A:S.extend([v^a for v in S])
    return S
def incidence(edges,m):
    return [sum(1<<j for j,e in enumerate(edges) if i in e) for i in range(m)]
def generate():
    rng=Random(600001);out=[];attempts=Counter()
    for name in ['cycle','wheel','grid','dense','sparse','simplex']:
        for rep in range(8):
            while True:
                attempts[name]+=1
                if name=='cycle':H=incidence([(i,(i+1)%9) for i in range(9)],8)
                elif name=='wheel':H=incidence([(i,(i+1)%8) for i in range(8)]+[(i,8) for i in range(8)],8)
                elif name=='grid':H=incidence([(i,j) for i,j in combinations(range(9),2) if abs(i%3-j%3)+abs(i//3-j//3)==1],8)
                elif name=='simplex':H=[sum(1<<(v-1) for v in range(1,16) if v>>i&1) for i in range(4)]
                else:H=[sum(1<<j for j in range(14) if rng.random()<(0.5 if name=='dense' else .25)) for i in range(8)]
                if min(x.bit_count() for x in H)>=2 and len(set(span(H)))==2**len(H):break
            cols=sorted(set(j for h in H for j in bits(h)));rng.shuffle(cols);rng.shuffle(H)
            H=[sum(1<<i for i,j in enumerate(cols) if h>>j&1) for h in H]
            out.append(dict(name=name,rep=rep,H=H,n=len(cols)))
    print('draws',sorted(attempts.items()))
    write('inputs.json',out)
if __name__=='__main__':
    t=now();generate();write('data_ns.json',now()-t)

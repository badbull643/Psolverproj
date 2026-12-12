"""Selection only sees the candidate response and protected classes, no hidden key."""
from collections import Counter
from itertools import product
from tables import data
import json,time
from pathlib import Path
def test(T,partition,a):
    n=len(T);V=range(n);e=T.index(tuple(V))
    inv=[r.index(e) for r in T]
    base=[(x==e,T[x][x]==e,T[T[x][x]][x]==e) for x in V]
    rows=[];labels='xXyYaA'
    for l in (2,3,4):
        for w in product(labels,repeat=l):
            word=''.join(w)
            if not ('x' in word.lower() and 'a' in word.lower()) or any(i==j.swapcase() for i,j in zip(w,w[1:])):continue
            f=[]
            for x in V:
                v=0
                for y in V:
                    D=dict(zip(labels,(x,inv[x],y,inv[y],a,inv[a])));z=e
                    for c in w:z=T[z][D[c]]
                    v+=z==e
                f.append(v)
            seen={};preserve=all(seen.setdefault(k,x)==x for k,x in zip(partition,f))
            gain=sum(base[x]==base[y] and f[x]!=f[y] for x in V for y in range(x))
            rows.append(dict(word=word,gain=gain,allowed=preserve))
    return rows
def main():
    t=time.perf_counter_ns()
    proof=json.loads(Path('witnesses.json').read_text())
    kind,name,rep,T,p=next(data())
    assert name=='A5' and rep==0
    from check_a5 import even
    from itertools import permutations
    a=p[[v for v in permutations(range(5)) if even(v)].index((1,2,3,4,0))]
    rows=test(T,proof['A5_0']['partition'],a)
    select=max((r for r in rows if r['allowed']),key=lambda r:r['gain'])
    stop=time.perf_counter_ns()
    gold=json.loads(Path('a5_full.json').read_text())
    assert len(rows)==len(gold)==624
    assert all(r['word']==g['word'] and r['gain']==g['gain'] for r,g in zip(rows,gold))
    Path('screen.json').write_text(json.dumps(rows,sort_keys=True)+'\n')
    print('selected',select,'score and setup ns',stop-t)
    print(Counter((r['allowed'],r['gain'],g['exact']) for r,g in zip(rows,gold)))
    print('word table reads',sum(len(r['word'])*3600 for r in rows))
if __name__=='__main__':main()

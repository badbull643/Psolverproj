"""Exhaust relative generator counts by subgroup BFS. One representative per class."""
from tables import data
from guarantee import grow
from collections import Counter,deque
from pathlib import Path
import time,json
def shortest(T,C):
    n=len(T)
    pending=deque([(list(C),())]);seen={tuple(sorted(C))};cost=0;attempts=0
    while pending:
        U,w=pending.popleft()
        if len(U)==n:return list(w),cost,attempts,len(seen)
        for u in range(n):
            if u in U:continue
            B,r=grow(T,U+[u],U+[u]);cost+=r;attempts+=1
            key=tuple(sorted(B))
            if len(B)==n:return list(w+(u,)),cost,attempts,len(seen)+1
            if key not in seen:seen.add(key);pending.append((list(key),w+(u,)))
    raise ValueError()
def main():
    start=time.perf_counter_ns();out=[]
    for kind,name,rep,T,p in data():
        if kind not in ('exposed','group') or rep:continue
        V=tuple(range(len(T)));e=T.index(V);I=[r.index(e) for r in T]
        seen=set();counts=Counter()
        for a in V:
            if a in seen:continue
            C=[u for u in V if T[a][u]==T[u][a]]
            O={T[T[u][a]][I[u]] for u in V}
            seen.update(O)
            w,reads,attempts,visited=shortest(T,C)
            # Independently check the reported witnesses moving the anchor through its class.
            R={a};stack=[a]
            for x in stack:
                for u in C+w:
                    y=T[T[u][x]][I[u]]
                    if y not in R:stack.append(y);R.add(y)
            assert R==O
            counts[len(w)]+=len(O)
            out.append(dict(group=name,a=a,size=len(O),w=w,reads=reads,attempts=attempts,visited=visited))
        print(name,dict(counts))
    Path('rank.json').write_text(json.dumps(out,sort_keys=True)+'\n')
    print('time ns',time.perf_counter_ns()-start)
if __name__=='__main__':main()

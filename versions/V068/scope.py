"""Explore sufficiency and necessity for classes beyond A5. Uses group promise."""
import json,time
from pathlib import Path
from tables import data
from guarantee import grow,binds
def run():
    out=[]
    for kind,name,rep,T,p in data():
        if kind!='group' or rep:continue
        V=tuple(range(len(T)));e=T.index(V);I=[r.index(e) for r in T]
        inner=[tuple(T[T[u][x]][I[u]] for x in V) for u in V]
        full=[{f[x] for f in inner} for x in V]
        c=dict(group=name,pairs=0,closure=0,generate=0,orbit=0)
        for a in V:
            C=[u for u in V if inner[u][a]==a]
            for u,m in enumerate(inner):
                J=C+[u];U,_=grow(T,J,J);size,*_=binds(T,a,m)
                exact=all({inner[y][x] for y in U}==full[x] for x in V)
                assert (size<len(T) or len(U)==len(T)) and (len(U)<len(T) or exact)
                c['pairs']+=1;c['closure']+=int(size==len(T));c['generate']+=int(len(U)==len(T));c['orbit']+=int(exact)
        out.append(c)
    return out
if __name__=='__main__':
    start=time.perf_counter_ns();S=run()
    print(*S,sep='\n');print('total ns',time.perf_counter_ns()-start)
    Path('scope.json').write_text(json.dumps(S,sort_keys=True)+'\n')

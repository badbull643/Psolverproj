from itertools import product,permutations
from collections import Counter
from pathlib import Path
import json,time
from tables import data,even
def clock():return time.perf_counter_ns()
def saved(n):return json.loads(Path(n+'.json').read_text())
def generate(T,a):
    e=T.index(tuple(range(len(T))));I=[r.index(e) for r in T]
    words=[];cost=0;V=range(len(T))
    for l in (2,3,4):
        for w in product('xXyYaA',repeat=l):
            s=''.join(w)
            if not {'x','a'}<=set(s.lower()) or any(i.swapcase()==j for i,j in zip(w,w[1:])):continue
            f=[]
            for x in V:
                hits=0
                for y in V:
                    d=dict(zip('xXyYaA',[x,I[x],y,I[y],a,I[a]]))
                    z=e
                    for c in w:z=T[z][d[c]]
                    hits+=z==e
                f.append(hits)
            cost+=len(T)**2*l
            words.append((s,f))
    return words,cost
def first(T):
    n=len(T);V=tuple(range(n));seen=set();A=[]
    for p in [V]+list(T)+list(zip(*T)):
        if p not in seen and len(set(p))==n:seen.add(p);A.append(p)
    tests=checks=0
    for p in A:
        for q in A:
            tests+=1
            f=tuple(q[i] for i in p)
            if f==V:continue
            ok=True
            for i in V:
                for j in V:
                    checks+=1
                    if T[f[i]][f[j]]!=f[T[i][j]]:ok=False;break
                if not ok:break
            if ok:return f,dict(atom_entries=2*n*n,composites=tests,comp_entries=tests*n,cell_tests=checks)
def generated(T,A,e):
    work=[e];S={e}
    for x in work:
        for a in A:
            if T[x][a] not in S:work.append(T[x][a]);S.add(T[x][a])
    return S
def main():
    st=clock();generator=data()
    _,_,_,T,p=next(generator)
    V=tuple(range(len(T)));e=T.index(V);I=[r.index(e) for r in T]
    a=p[[x for x in permutations(range(5)) if even(x)].index((1,2,3,4,0))]
    t=clock();words,cost=generate(T,a);t2=clock()
    base=[(i==e,T[i][i]==e,T[T[i][i]][i]==e) for i in V]
    gain=[sum(base[x]==base[y] and f[x]!=f[y] for x in V for y in range(x)) for _,f in words]
    build=clock();out=[];conj=lambda u: tuple(T[T[u][x]][I[u]] for x in V)
    times=Counter();M=[conj(u) for u in V];assert len(set(M))==len(V)
    C=[u for u in V if M[u][a]==a];anchors=sorted({p[a] for p in M})
    for u,g in enumerate(M):
        t0=clock();allowed=[];probes=0
        for i,(_,f) in enumerate(words):
            for x in V:
                probes+=1
                if f[x]!=f[g[x]]:break
            else:allowed.append(i)
        best=max(allowed,key=lambda i:gain[i]);early=next(i for i in allowed if gain[i])
        times['screen_ns']+=clock()-t0
        group=generated(T,C+[u],e)
        out.append(dict(u=u,central=u in C,normalizes=sorted(M[u][c] for c in C)==sorted(C),size=len(group),allowed=allowed,best=best,early=early,probes=probes))
    gold=saved('a5_full');assert all(r['word']==w and r['gain']==v for r,(w,_),v in zip(gold,words,gain))
    for r in out:
        r['wrong']=sum(gain[i]>0 and not gold[i]['exact'] for i in r['allowed'])
        r['best_exact']=gold[r['best']]['exact'];r['early_exact']=gold[r['early']]['exact']
        assert r['size']<len(V) or not r['wrong']
    perf=[]
    for rep,(Q,perm) in enumerate([(T,p),tuple(next(generator)[3:])]):
        s=clock();m,record=first(Q);times['first_ns_'+str(rep)]=clock()-s
        link=[perm[p.index(i)] for i in V];back=[link.index(i) for i in V]
        u=M.index(tuple(back[m[link[x]]] for x in V))
        assert sorted(m)==list(V) and all(m[Q[x][y]]==Q[m[x]][m[y]] for x in V for y in V)
        perf.append(dict(rep=rep,u=u,**record,extra_check_cells=len(V)**2,winner=words[out[u]['best']][0],success=out[u]['best_exact'],remaining_wrong=out[u]['wrong']))
    coverage=Counter()
    for b in anchors:
        central=[u for u in V if M[u][b]==b]
        for u in V:coverage[len(generated(T,central+[u],e))]+=1
    Path('partial.json').write_text(json.dumps(dict(a=a,centralizer=C,rows=out,first=perf,coverage=coverage),sort_keys=True)+'\n')
    print('centralizer',C,'anchors',len(anchors),'coverage',coverage)
    print(Counter((r['size'],r['wrong'],r['best_exact'],r['early_exact']) for r in out))
    print('table reads',cost,'probes total',sum(r['probes'] for r in out),'sample first',perf)
    print('timing ns',dict(times,bank=t2-t,gains=build-t2,full=clock()-st))
if __name__=='__main__':main()

import itertools as it, math, time, json
from fractions import Fraction as F
from functools import lru_cache
import sympy as S
from collections import Counter
from pathlib import Path

def timed(fn):
    t=time.perf_counter_ns(); x=fn(); x['ms']=(time.perf_counter_ns()-t)/1e6;return x

def p1():
    cases=sorted({F(a,b) for a in range(-40,41) for b in range(1,17)})
    steps=0; worst=(0,''); valid=0
    for a in cases:
        z=a/2; delta=min(z-math.floor(z),math.ceil(z)-z)
        bound=math.ceil(1/delta)+2 if delta else 50
        total=0; fail=0
        for n in range(1,bound+1):
            steps+=1;total+=math.floor(n*a)
            if total%n:fail=n;break
        assert bool(fail)==bool(delta)
        if fail>worst[0]:worst=(fail,str(a))
        valid+=not fail
    return dict(cases=len(cases),valid=valid,rejected=len(cases)-valid,steps=steps,worst_first_failure=worst)

def p2():
    checks=0
    for a,b in it.product(range(1,61),repeat=2):
        m=a*b+1
        assert (pow(a,-1,m)+b)%m==(pow(b,-1,m)+a)%m==0
        zero=(a+1)%m==(b+1)%m==0
        assert zero==(a==b==1);checks+=1
    return dict(pairs=checks,obstructions=checks-1,exception=[1,1])

def p4():
    p,q,w,r=S.symbols('p q w r', positive=True); a=p+q;s=a+w;b=q+w;c=p+w
    u=S.factor((c*c+a*a-b*b)/(2*a));v=2*s*r/a
    X=S.factor(2*p-2*r*(u-a)/v-a);Y=S.factor(2*p-2*r*u/v)
    h=r*w/a;H=a*r/(2*w)
    k=(u+a)/2-p;l=u/2-p
    D1=k*l+h*h;D2=(Y-a/2)*(X-a/2)+H*H
    C1=a*h/2;C2=(Y-X)*H
    identity=S.factor(S.cancel((D1*C2+D2*C1)/r).subs(r**2,p*q*w/s))
    assert identity==0
    assert S.factor(Y-X)==a*w/s or S.simplify(Y-X-a*w/s)==0
    count=0
    # Independent rational arithmetic on squared heights and cross products divided by r
    for P,Q,W in it.product(range(1,15),repeat=3):
        A=P+Q;ss=A+W;B=Q+W;C=P+W
        U=F(C*C+A*A-B*B,2*A); R2=F(P*Q*W,ss)
        x=2*P-F(A,ss)*(U-A)-A;y=2*P-F(A,ss)*U
        d1=((U+A)/2-P)*(U/2-P)+R2*F(W,A)**2
        d2=(y-F(A,2))*(x-F(A,2))+R2*F(A,2*W)**2
        c1=F(W,2);c2=(y-x)*F(A,2*W)
        assert 0<x<y<A and c1>0 and c2>0 and d1*c2+d2*c1==0
        count+=1
    return dict(symbolic=str(identity),rational_triples=count,domain='all positive p,q,w; stronger than official side-order requirement')

def run_policy(rows,cols,world):
    monsters={(i+1,c) for i,c in enumerate(world)}; visited=0; trials=0
    def travel(path):
        nonlocal trials,visited
        trials+=1;prev=None
        for p in path:
            assert 0<=p[0]<rows and 0<=p[1]<cols
            if prev is None:assert p[0]==0
            else:assert abs(p[0]-prev[0])+abs(p[1]-prev[1])==1
            prev=p;visited+=1
            if p in monsters:return p
            if p[0]==rows-1:return None
        raise AssertionError('unfinished path')
    hit=travel([(0,0)]+[(1,j) for j in range(cols)]);assert hit is not None
    c=hit[1]
    if rows==3:
        j=0 if c else 1;assert travel([(i,j) for i in range(rows)]) is None
    elif 0<c<cols-1:
        for j in (c-1,c+1):
            if travel([(0,j),(1,j),(2,j),(2,c)]+[(i,c) for i in range(3,rows)]) is None:break
        else:raise AssertionError('no route')
    else:
        # reflect columns when hit right edge; step along diagonal, then after hit enter the known-safe row from above
        flip=lambda p:(p[0],cols-1-p[1]) if c else p
        path=[(0,1),(1,1)]
        for i in range(1,rows-2):path.extend([(i,i+1),(i+1,i+1)])
        path.append((rows-1,rows-2))
        hit=travel(list(map(flip,path)))
        if hit is not None:
            i,j=flip(hit);assert i>=2 and j in (i,i+1)
            end=path.index((i-1,i-1));repair=path[:end+1]+[(i,k) for k in range(i-1,-1,-1)]+[(k,0) for k in range(i+1,rows)]
            assert travel(list(map(flip,repair))) is None
    return trials,visited

def policy_suite():
    out=[]
    for rows,cols in [(3,2),(4,3),(5,4),(6,5),(7,6),(8,7),(9,8),(5,5),(6,6)]:
        t=time.perf_counter_ns();counts=Counter();base=Counter();vis=0;basevis=0
        for world in it.permutations(range(cols),rows-2):
            trials,v=run_policy(rows,cols,world);counts[trials]+=1;vis+=v
            # straight columns in fixed order, failed column cost until monster, success traverses rows
            first=next(j for j in range(cols) if j not in world);base[first+1]+=1
            basevis+=rows+sum(world.index(j)+2 for j in range(first))
        out.append(dict(rows=rows,cols=cols,worlds=sum(counts.values()),attempts=dict(counts),baseline=dict(base),visits=vis,baseline_visits=basevis,ms=(time.perf_counter_ns()-t)/1e6))
    return {'cases':out}

class Cap(Exception):pass

def minimax(rows,cols,cap=20000):
    t=time.perf_counter_ns();worlds=list(it.permutations(range(cols),rows-2));W=len(worlds);whole=(1<<W)-1
    cells=[(i,j) for i in range(rows) for j in range(cols)];idx={p:i for i,p in enumerate(cells)}
    masks=[0]*len(cells)
    for k,world in enumerate(worlds):
        for i,c in enumerate(world):masks[idx[i+1,c]]|=1<<k
    neighbors=[]
    for i,j in cells:neighbors.append([idx[p] for p in [(i-1,j),(i+1,j),(i,j-1),(i,j+1)] if p in idx])
    top=list(range(cols));goal=set(range((rows-1)*cols,rows*cols));nodes=queries=0
    @lru_cache(None)
    def solve(B):
        nonlocal nodes,queries
        nodes+=1
        if nodes>cap:raise Cap
        safe=set(top);todo=top[:];front=set()
        while todo:
            v=todo.pop()
            for z in neighbors[v]:
                if z in safe:continue
                if not masks[z]&B:safe.add(z);todo.append(z)
                elif masks[z]&B!=B:front.add(z)
        if safe&goal:return 0
        # An explicit world always has an empty column, so some uncertain frontier exists
        assert front
        best=cols
        for z in sorted(front):
            queries+=1;hit=B&masks[z];miss=B^hit
            best=min(best,max(1+solve(hit),solve(miss)))
            if best==1:break # no zero-failure solution unless guaranteed-safe path (closure above)
        return best
    try:res=solve(whole)+1;status='exact'
    except Cap:res=None;status='cap'
    return dict(rows=rows,cols=cols,worlds=W,attempts=res,status=status,states=nodes,queries=queries,cache_hits=solve.cache_info().hits,ms=(time.perf_counter_ns()-t)/1e6)

def p6():
    out=[]
    for n in range(1,7):
        t=time.perf_counter_ns();valid=0;maxg=0;hist=Counter();checks=0;maps=0;witness=None
        for f in it.product(range(n),repeat=n):
            maps+=1;ok=True
            for x in range(n):
                for y in range(x,n):
                    checks+=1
                    if f[(x+f[y])%n]!=(f[x]+y)%n and f[(f[x]+y)%n]!=(x+f[y])%n:ok=False;break
                if not ok:break
            if not ok:continue
            valid+=1;g={(f[x]+f[-x%n])%n for x in range(n)};hist[len(g)]+=1
            if len(g)>maxg:maxg=len(g);witness=f
            assert len(g)<=2 and len(set(f))==n and f[0]==0
        out.append(dict(n=n,maps=maps,valid=valid,range_hist=dict(hist),max_range=maxg,witness=witness,checks=checks,ms=(time.perf_counter_ns()-t)/1e6))
    return {'cases':out}

if __name__=='__main__':
    results={}
    for name,fn in [('P1',p1),('P2',p2),('P4',p4),('P5_policy',policy_suite),('P5_minimax',lambda:{'cases':[minimax(*x) for x in [(3,2),(4,3),(5,4),(5,5),(6,5)]]}),('P6',p6)]:
        results[name]=timed(fn);print(name,json.dumps(results[name]),flush=True)
    Path('diagnostic_results.json').write_text(json.dumps(results,indent=2)+'\n')

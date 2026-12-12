from audit import *
from experiment import run,price
from search import add,fit,value,solve
from model import ones
from time import perf_counter_ns as ns
from random import Random
from statistics import median
def polar(p,c):
    v=[0]*p
    for k,(i,j) in enumerate(combinations(range(p),2),p+1):
        if c>>k&1:v[i]|=1<<j;v[j]|=1<<i
    return v
def first(M):
    p,V,C,A=M;N=1<<p
    proof=[]
    for i,b in enumerate(A):
        if b==V:return ['const',i],proof
    live=[]
    for i,j in combinations(range(len(A)),2):
        if A[i]|A[j]!=V:continue
        F=A[i]^A[j];Y=V^A[i];B={}
        for k,w in enumerate(C+[V]):add(B,w&F,1<<k)
        q=fit(B,Y)
        if q is not None:return ['gate',i,j,q,0,0],proof
        live.append((i,j,F,Y,B))
    for i,j,F,Y,B in live:
        E=C+[V]+[a&b for a,b in combinations(C,2)]
        for k in range(p+1,len(E)):add(B,E[k]&F,1<<k)
        c=fit(B,Y)
        if c is None:
            # Solve transpose for an odd dependence. Work in a column basis with the target last.
            D={}
            for x in ones(F):
                z=sum((a>>x&1)<<k for k,a in enumerate(E+[Y]))
                add(D,z,1<<x)
                tag=fit(D,1<<len(E))
                if tag is not None:break
            assert tag and dot(tag,Y) and all(not dot(tag,a) for a in E)
            proof.append([i,j,'blocked',tag]);continue
        m=polar(p,c)
        a=next(i for i,r in enumerate(m) if r);b=next(ones(m[a]))
        u,v=m[a],m[b]
        if all(w==((v if u>>k&1 else 0)^(u if v>>k&1 else 0)) for k,w in enumerate(m)):
            proof.append([i,j,'factor',c])
            return ['gate',i,j,(c&(2*N-1))^(u&v),u,v],proof
        if len(B)==len(E):
            proof.append([i,j,'unique',c]);continue
        r=solve((p,V,C,[A[i],A[j]]),'direct');z=r['answer']
        proof.append([i,j,'fallback',c,r['cost']])
        if z:
            z[1:3]=[i,j];return z,proof
    return None,proof
def small():
    r=Random(734999)
    for h in range(10000):
        p=4;u,v=r.sample(range(1,16),2);c=r.randrange(32)
        D=[4,2,[(1<<(dot(x|16,c)^dot(x,u)*dot(x,v))) if r.random()<.65 else 3 for x in range(16)]]
        M=compile_task(D);a,b=first(M)
        if a and b and b[-1][2]=='fallback':
            q=b[-1][3]
            assert len(independent(enumerate(polar(p,q))))==4
            assert all(row>>value(a,x,p)&1 and row>>dot(expand(x,p),q)&1 for x,row in enumerate(D[2]))
            return dict(trial=h,D=D,answer=a,proof=b)
    raise AssertionError
if __name__=='__main__':
    I=load('inputs');R=load('plans');T={};S={};arms=['guided','direct','quad','first']
    for rep in range(3):
        for i,(k,D) in enumerate(I.items()):
            shift=(i+rep)%4
            for arm in arms[shift:]+arms[:shift]:
                if arm=='first':
                    t=ns();M=compile_task(D);a,b=first(M)
                    p,V,C,A=M
                    if a:
                        for x in range(1<<p):assert A[value(a,x,p)]>>x&1
                    dur=ns()-t
                    assert bool(a)==bool(R[k+':guided']['answer'])
                    assert S.setdefault(k,[a,b])==[a,b]
                else:
                    r,times,_=run(D,arm);dur=sum(times);assert json.loads(json.dumps(r))==R[k+':'+arm]
                T.setdefault(k+':'+arm,[]).append(dur)
    save('control',S);save('control_times',T);save('exception',small())
    for g in ('fresh','design','mixed','old','extra'):
        U=[k for k in I if (not k.startswith('old') if g=='fresh' else not k.startswith('old') and R[k+':guided']['status']=='nonlinear' if g=='extra' else k.startswith(g))]
        print(g,Counter(z[2] for k in U for z in S[k][1]),{arm:round(median(sum(T[k+':'+arm][j] for k in U) for j in range(3))/1e6,3) for arm in arms})
    print(small())

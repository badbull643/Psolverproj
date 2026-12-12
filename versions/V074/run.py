from engine import *
from time import perf_counter_ns as ns
import sys
sys.path.insert(0,'inherited')
from control import first
from search import solve,value
from model import compile_task
def regression():
    for k,d in load('inherited/inputs').items():
        if len(d)==3:yield k,[2]+d
        else:
            p,V,C,A=compile_task(d)
            yield k,[2,p,len(A),[sum(1<<j for j,z in enumerate(A) if z>>x&1) for x in range(1<<p)]]
def once(D,arm):
    t=ns();M=compile_rows(D);p,V,A=M
    if arm=='lookup':
        s=ns();a=[];d=dict(cost={},log=[])
        for row in D[3]:
            if not row:a=None;break
            a.append(low(row))
        d['plan']=a;u=ns()
        if a:
            for x,j in enumerate(a):assert D[3][x]>>j&1
        w=ns();d.update(reads=p if a else -1,depth=p if a else -1)
    else:
        P,U=catalogue(D);s=ns();d=branch(D,M,P,U,arm);u=ns();a=d['plan']
        if a:
            q,L,R=a
            for x,row in enumerate(D[3]):
                v,i,j=(L,R)[P[q]>>x&1]
                assert row>>((i,j)[P[v]>>x&1])&1
        w=ns()
        if a:
            d['reads']=max((U[q]|U[v]).bit_count() for v,i,j in (L,R))
            d['depth']=int(bool(q))+int(bool(L[0] or R[0]))
        else:d.update(reads=-1,depth=-1)
    return d,[s-t,u-s,w-u]
def gate(D,arm):
    t=ns();M=compile_task(D);p,V,C,A=M;s=ns()
    if arm=='first':
        a,h=first(M);r=dict(answer=a,proof=h)
    else:r=solve(M,arm);a=r['answer']
    u=ns()
    if a:
        for x,b in enumerate(D[2]):assert b>>value(a,x,p)&1
    return r,[s-t,u-s,ns()-u]
def bench(name,I,func,arms,reps=3):
    R={};T={}
    for j in range(reps):
        for i,(k,D) in enumerate(I.items()):
            z=(i+2*j)%len(arms) if len(arms)>4 else (i+j)%len(arms)
            for arm in arms[z:]+arms[:z]:
                a,t=func(D,arm);h=k+':'+arm
                assert R.setdefault(h,a)==a
                T.setdefault(h,[]).append(t)
        print(name,j+1,flush=True)
    save(name,R);save(name+'_times',T)
if __name__=='__main__':
    t=ns();I=dict(make());u=ns();G=dict(partial());s=ns();O=dict(regression());w=ns()
    save('generation',[u-t,s-u,w-s]);save('tasks',I);save('partial',G)
    arms=['packed','algebra','direct','screen','learn','hybrid','ordinary','common','lookup']
    bench('trial',I,once,arms)
    bench('gate',G,gate,['first','guided','direct','quad'])
    bench('old',O,once,['packed','hybrid','common'],1)

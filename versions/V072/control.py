from solver import objects,depth,bits
from second import walk,dump
from validate import impossible,equation
from time import perf_counter_ns as ns
from functools import lru_cache
from pathlib import Path
import json
def project(D):
    kind,n,N,X,U,rules=D;p=len(X);size=1<<p;V=(1<<size)-1
    O=objects(kind,n,U)
    col=[sum(1<<x for x in range(size) if (x>>i)&1) for i in range(p)]
    bad={w:0 for w in O}
    for loss,E in rules:
        B={};S=V
        for a,b in list(E)+[(m,2<<i) for i,m in enumerate(X)]:
            while a:
                i=a.bit_length()-1
                if i not in B:B[i]=a,b;break
                c,d=B[i];a^=c;b^=d
            else:
                F=V if b&1 else 0
                for j in bits(b>>1):F^=col[j]
                S&=~F
            if not S:break
        for w in O:
            if loss&w:bad[w]|=S
    return V,col,bad
def go(D,raw):
    start=ns();V,col,bad=project(D);mid=ns()
    def common(S):return next((w for w,M in bad.items() if not M&S),None)
    if not raw:
        masks=[0]
        for v in col:masks.extend([x^v for x in masks])
        questions=list(enumerate(masks))[1:]
    else:questions=[(1<<j,c) for j,c in enumerate(col)]
    @lru_cache(None)
    def rec(S,d):
        w=common(S)
        if w:return [w]
        if d:
            for a,F in questions:
                R=S&F
                if R==0 or R==S:continue
                if d==1:
                    u=common(S^R)
                    if u:
                        v=common(R)
                        if v:return [a,[u],[v]]
                else:
                    L=rec(S^R,d-1)
                    if L:
                        H=rec(R,d-1)
                        if H:return [a,L,H]
    for d in range((len(col) if raw else 2)+1):
        plan=rec(V,d)
        if plan:break
    score=depth(plan) if plan else -1
    check=ns()
    if plan:
        for P,w in walk(plan):
            for lost,E in D[5]:
                if w&lost:assert impossible(list(E)+[(equation(D[3],a),b) for a,b in P])
    return [score,plan],[mid-start,check-mid,ns()-check]
def read(f):return json.loads(Path(f+'.json').read_text())
if __name__=='__main__':
    R=read('records');two=read('depth2');C={};T={}
    for rep in range(3):
        for name,D in (read('inputs')|read('fresh')).items():
            if D[2]>15:continue
            for raw in ([False] if name.startswith('fresh') else [False,True]):
                key=name+(':primitive' if raw else ':two')
                data,t=go(D,raw)
                old=R[name+':direct']['result'] if raw else two[name+':basis']['plan']
                assert data[0]==(depth(old) if old else -1)
                assert C.setdefault(key,data)==data
                T.setdefault(key,[]).append(t)
    dump('projected',C);dump('projected_time',T)
    for arm,flag in [('primitive',False),('two',False),('two',True)]:
        K=[k for k in C if k.endswith(arm) and k.startswith('fresh')==flag]
        print(arm,flag,len(K),[round(sum(sum(T[k][i]) for k in K)/1e6,3) for i in range(3)],'projection only',[round(sum(T[k][i][0] for k in K)/1e6,3) for i in range(3)])

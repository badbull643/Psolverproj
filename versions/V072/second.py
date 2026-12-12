from solver import Problem,reduce_eq,back,objects,observe,parity,bits,depth
from cases72 import bank
from fresh import fresh
from validate import valid
from pathlib import Path
from time import perf_counter_ns as ns
from itertools import combinations
import json,csv
def feature(x,p):
    a=(x<<1)|1;i=p+1
    for j in range(p):
        if x>>j&1:a|=(x>>(j+1))<<i
        i+=p-j-1
    return a
def insert(B,x):
    while x:
        k=x.bit_length()-1
        if k not in B:B[k]=x;return True
        x^=B[k]
    return False
def representatives(s):
    banks={j:{} for j in bits(s.U)};rows={};orig=[]
    for idx,(loss,E) in enumerate(s.rules):
        B=reduce_eq(E,s.C)
        if B is None:continue
        base=back(B);x=observe(s.X,base);directions={};hops=[]
        for i in range(s.N):
            if i in B:continue
            a=back(B,1<<i)^base;z=observe(s.X,a)
            if insert(directions,z):hops.append((a,z))
        axes=[(0,0)]+hops+[(a^b,y^z) for (a,y),(b,z) in combinations(hops,2)]
        for a,z in axes:
            s.C['generated']+=1;u=x^z;m=feature(u,s.p);missing=0
            for j in bits(loss):
                if insert(banks[j],m):missing|=1<<j
            if missing:
                rows[u]=rows.get(u,s.U)&~missing
                orig.append([idx,base^a,missing]);s.C['basis']+=missing.bit_count()
    return list(rows.items()),orig
def synth(O,p,rows,C):
    bad={a:0 for a in O};V=(1<<len(rows))-1;X=[0]*p
    for i,(x,allowed) in enumerate(rows):
        for j in bits(x):X[j]|=1<<i
        for w in O:
            if w&~allowed:bad[w]|=1<<i
    def const(B):return next((w for w in O if not B&bad[w]),None)
    a=const(V)
    if a:return [a]
    masks=[0]
    for j in range(p):masks.extend([x^X[j] for x in masks])
    memo={}
    def branch(B):
        if B in memo:return memo[B]
        w=const(B)
        if w:return [w]
        for q,mask in enumerate(masks[1:],1):
            C['split']+=1
            l=const(B&~mask)
            if l:
                r=const(B&mask)
                if r:
                    memo[B]=[q,[l],[r]];return memo[B]
        memo[B]=None
    a=branch(V)
    if a:return a
    for q,M in enumerate(masks[1:],1):
        if not M or M==V:continue
        L=branch(V^M)
        if L:
            H=branch(M)
            if H:return [q,L,H]
def walk(t,P=()):
    if len(t)==1:yield P,t[0]
    else:
        for i in (0,1):yield from walk(t[i+1],P+((t[0],i),))
def run(D,mode):
    t=ns();s=Problem(D);O=objects(s.k,s.n,s.U);orig=[]
    if mode in ['basis','table']:
        if mode=='table':rows=s.table(True)
        else:rows,orig=representatives(s)
        plan=synth(O,s.p,rows,s.C)
    else:
        for _ in range(2**s.N+1):
            rows=list(s.seen.values());s.C['rounds']+=1
            plan=synth(O,s.p,rows,s.C)
            if not plan:break
            for P,w in walk(plan):
                h=s.fail(P,w)
                if h is not None and mode=='first':break
            if len(rows)==len(s.seen):break
        else:raise AssertionError
    u=ns()
    if plan:
        for P,w in walk(plan):
            from validate import equation,impossible
            for loss,E in s.rules:
                if w&loss:assert impossible(list(E)+[(equation(s.X,q),b) for q,b in P])
            assert w in O
    v=ns()
    return dict(plan=plan,score=depth(plan) if plan else -1,examples=len(rows),trace=s.tr,points=list(s.seen),origin=orig,C=dict(s.C)),[u-t,v-u]
def dump(f,d):Path(f+'.json').write_text(json.dumps(d,sort_keys=True,separators=(',',':'))+'\n')
if __name__=='__main__':
    D={a:d for a,d in bank() if d[2]<=10};G=dict(fresh());dump('fresh',G)
    out={};clocks={}
    for r in range(3):
        for i,(name,d) in enumerate((D|G).items()):
            arms=['table','first','batch','basis'];j=(r+i)%4;z=set()
            for arm in arms[j:]+arms[:j]:
                key=name+':'+arm;data,t=run(d,arm);z.add(data['score'])
                assert out.setdefault(key,data)==data
                clocks.setdefault(key,[]).append(t)
            assert len(z)==1,(name,z)
        if not r:dump('depth2',out)
        print('pass',r+1,flush=True)
    dump('depth2_time',clocks)

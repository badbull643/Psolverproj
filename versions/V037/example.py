from engine import *
from challenge_helpers import first
C=[66,78,101,51,27,5]
def policy(x):
    a,b,c,d,e,f=[x>>i&1 for i in range(6)]
    if d:
        if a^b:return 1 if e else 4
        return 6 if c else 5
    if not f:
        if c:return 5
        return 4 if e else 0
    if not b:return 5 if c else 2
    return 4 if e else 3
for x in range(64):
    y=reduce(xor,(v for i,v in enumerate(C) if x>>i&1),1)
    assert y>>policy(x)&1
R=first(C,1,[1]*6)
print('base429',R[:2],[(i,h,k,r) for i,h,k,r in R[2] if set(h)<={3,4}])
print('multiples')
for times in (1,2,4,16):
    print(times,solve(C*times,1,[127],[1]*(6*times))[0],discard(C*times,[1]*(6*times))[0])
# weighted cases in which even the best odd-side-only continuation loses
W,S=json.load(open('challenge.json'))
for m in (6,7,8):
    subset=[(i,a,d) for i,(k,V,a,d) in enumerate(S) if k==m]
    print(m,len(subset),sum(a!=d for i,a,d in subset),sum(W['base'+str(i)][1]>a for i,a,d in subset if a!=d))
print('primary optima changed',sum(json.loads(a)['rank'][0]!=json.loads(b)['rank'][0] for a,b in zip(open('initial.jsonl'),open('raw.jsonl'))))
def work(P):
    if type(P)==dict:return 0j
    H,f,l,r,prev,k=P
    return complex(1,prev.bit_count())+work(l)+work(r)
print('internal nodes and earlier-bit uses',sum(work(json.loads(l)['rank'][4]) for l in open('raw.jsonl')))

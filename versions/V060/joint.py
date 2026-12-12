"""Retrospective study. Share the work of several composed questions."""
from data import *
from audit import table
def joint(H,n):
    m=len(H);d=(m-1).bit_length()
    targets=[0]*d;bins={}
    for i,h in enumerate(H):
        for j in bits(i):targets[j]^=h
    for j in range(n):
        s=sum(((x>>j)&1)<<k for k,x in enumerate(targets))
        if s:bins.setdefault(s,[]).append(1<<j)
    plan=[];seen=set()
    for s,items in bins.items():
        for j in range(0,len(items),2):
            q=sum(items[j:j+2]);plan.append((q,s))
            if q.bit_count()==1:seen.add(q)
    for k,t in enumerate(targets):
        z=0
        for q,s in plan:
            if s>>k&1:z^=q
        assert t==z
    cnt=0;witnesses=0
    for x in range(1<<n):
        y=sum(parity(x&h)<<i for i,h in enumerate(H))
        if y.bit_count()!=1:continue
        z=0;cnt+=1
        for q,s in plan:
            if parity(q&x):z^=s
        assert y==1<<z
        witnesses+=len(plan)+sum((1<<j) not in seen for j in bits(H[z]))
    return dict(planned=len(plan),touches=sum(q.bit_count() for q,s in plan),total=witnesses/cnt,checked=cnt),plan
if __name__=='__main__':
    t=now();plans=[];rows=[]
    for a in read('inputs.json'):
        result,plan=joint(a['H'],a['n'])
        rows.append(dict(family=a['name'],rep=a['rep'],**result));plans.append(plan)
    table('batch.csv',rows);write('batch.json',plans)
    for m in [2,4,8,16]:
        d=(m-1).bit_length()
        S=Counter()
        for c in range(1,1<<m):
            s=0
            for i in bits(c):s^=i
            S[s]+=1
        assert all(S[i]==1<<(m-d) for i in range(1,m))
        print(m, (1<<m)-1, (1<<(m-1))//2, sum(S[i]//2 for i in range(1,m)))
    write('joint_ns.json',now()-t)

"""Frozen synthetic suite. Generator is audit-only; runner prompts exclude reference data."""
import random,json,hashlib
from pathlib import Path
from engine import subst,term,val,apply,verify,bits,poly
ROOT=Path(__file__).resolve().parent

def ident(n):return [{1<<i} for i in range(n)]
def circuit(n,gates):
    F=ident(n)
    for target,cs in gates:
        from engine import mul
        p={0}
        for c in cs:p=mul(p,F[c])
        F[target]^=p
    return F

def evalmap(F,x):return sum(val(p,x)<<i for i,p in enumerate(F))

def build(id,n,family,seed,control=False):
    r=random.Random(seed);perm=list(range(n));r.shuffle(perm)
    # Four nonlinear shears in a chain and two linear changes; no hidden coordinates in prompts.
    a,b,c,d,e,f,g,h,i,j,k,l=perm[:12]
    gates=[(a,[b,c]),(b,[d,e]),(d,[f,g]),(h,[i,j]),(c,[h]),(k,[l])]
    # Change some orders across cases; inverse always reverse sequence.
    if seed in (6101,6106):
        if seed%2:gates[1],gates[2]=gates[2],gates[1]
    else: gates=[(d,[f,g]),(b,[d,e]),(a,[b,c]),(h,[i,j]),(c,[h]),(k,[l])]
    F=circuit(n,gates);inv=circuit(n,list(reversed(gates)))
    active=sorted([a,c,h,k] if family=='pairs' else [a,b,h,k])
    moves=[]
    if family=='pairs':
        for q in active[1:]:
            H=ident(n);H[active[0]]^={0};H[q]^={0};moves.append(H)
    else:
        for p,q in zip(active,active[1:]):
            H=ident(n);H[p],H[q]=H[q],H[p];moves.append(H)
    for q in range(n):
        if q not in active:
            H=ident(n);H[q]^={0};moves.append(H)
    # x -> y=F(x) -> H(y) -> F^-1(H(y)), simultaneous updates.
    rules=[]
    for H in moves:
        G=[subst(p,F) for p in H];K=[subst(p,G) for p in inv]
        rules.append({str(i):sorted(p) for i,p in enumerate(K) if p!={1<<i}})
    # Start and target sampled in hidden coordinates. Negative changes parity of active subset.
    ys=r.randrange(1<<n);start=evalmap(inv,ys)
    t=dict(id=id,n=n,degree=4,rules=rules,start=start,target=None)
    if control:
        path=[r.randrange(len(rules)) for _ in range(7)];x=start
        for step in path:x=apply(t,x,step)
        if x==start:path.append(len(rules)-1);x=apply(t,x,path[-1])
        t['target']=x
    else:
        path=None;yt=ys^(1<<r.choice(active))
        for q in r.sample([q for q in range(n) if q not in active],5):yt^=1<<q
        t['target']=evalmap(inv,yt)
    I=set()
    for q in active:I^=F[q]
    I.discard(0);assert max(m.bit_count() for m in I)<=t['degree'];assert verify(t,sorted(I),not control)
    if control:assert val(I,start)==val(I,t['target'])
    ref=dict(task=id,kind='reachable-control' if control else 'separated',family=family,seed=seed,hidden_circuit=gates,active=active,planted_invariant=sorted(I),path=path)
    return t,ref

def main():
    spec=[('K1',16,'pairs',6101,False),('K2',18,'swaps',6102,False),('K3',20,'pairs',6103,False),('K4',22,'swaps',6104,False),('K5',24,'pairs',6105,False),('K6',18,'pairs',6106,True),('K7',20,'swaps',6107,True)]
    tasks=[];refs=[]
    for s in spec:
        t,r=build(*s);tasks.append(t);refs.append(r);print(t['id'],t['n'],len(t['rules']),poly(r['planted_invariant']),len(r['planted_invariant']))
    # One precommitted seed per arm/task, paired within task; two additional planner seed sweeps.
    schedule=[dict(task=t['id'],arm=a,seed=51000+j) for j,t in enumerate(tasks) for a in ('A','B','C','D')]
    random.Random(51120).shuffle(schedule)
    # V5-2 amendment: add one dynamic-obstruction arm per task, preserving the original order.
    rr=random.Random(51121)
    for j,t in enumerate(tasks):schedule.insert(rr.randrange(len(schedule)+1),dict(task=t['id'],arm='E',seed=51000+j))
    pr=dict(version='concept-v5-2',budget=16,heuristic_weight=0.85,temperature=1.,expected_gguf='2bada8a7450677000f678be90653b85d364de7db25eb5ea54136ada5f3933730',tasks=tasks,schedule=schedule,full_column_cap=15000,full_work_cap=12000000,planner_seeds=list(range(20)))
    p=ROOT/'protocol.json';p.write_text(json.dumps(pr,indent=2)+'\n');(ROOT/'PROTOCOL.sha256').write_text(hashlib.sha256(p.read_bytes()).hexdigest()+'  protocol.json\n');(ROOT/'references.json').write_text(json.dumps(refs,indent=2)+'\n')
if __name__=='__main__':main()

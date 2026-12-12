"""Independent arithmetic, rank and transfer audit. Read paid data, never query during scoring."""
from pathlib import Path
from collections import defaultdict
import json,csv,sys
from math import gcd
from maps import cases
from run import locked,dump
from hashlib import sha256
from time import perf_counter_ns
def table(name,R):
    with open(name+'.csv','w',newline='') as f:
        w=csv.DictWriter(f,fieldnames=list(R[0]));w.writeheader();w.writerows(R)
def act(A,x):
    y=0
    while x:
        i=(x&-x).bit_length()-1
        y^=A[i];x^=1<<i
    return y
def insert(B,x):
    while x:
        k=x.bit_length()
        if k not in B:B[k]=x;return True
        x^=B[k]
    return False
def power(A):
    # Square-and-apply from least significant end, independent of policy implementation.
    L=[1<<j for j in range(len(A))];k=1009
    while k:
        if k%2:L=[act(A,x) for x in L]
        k//=2
        if k:A=[act(A,x) for x in A]
    return L
def cycle(A,x):
    t={};V=[]
    while True:
        j=x;m=1<<len(V)
        while j and j.bit_length() in t:
            a,b=t[j.bit_length()];j^=a;m^=b
        if not j:
            assert act(V+[x],m)==0
            return V,m
        t[j.bit_length()]=(j,m);V.append(x);x=act(A,x)
def validate(A,v,p,prior):
    # Generic orbit-order validation. Every step supplies an input to elimination.
    # Local cost uses one per stored or generated vector, two per probe or paired XOR.
    Q={};V=[];calls=0;cost=0;x=v
    for j in range(1,p.bit_length()+1):
        a=x;b=1<<(j-1);cost+=2
        while a:
            cost+=2;k=a.bit_length()
            if k not in Q:break
            u,w=Q[k];a^=u;b^=w;cost+=2
        if not a:
            while p.bit_length()>=j:
                p^=b<<(p.bit_length()-j);cost+=4
            return p==0,calls,cost
        if j==p.bit_length():return False,calls,cost
        Q[k]=a,b;V.append(x);cost+=2
        if j<=8:x=prior[j];cost+=1
        else:x=act(A,x);calls+=1
def main():
    locked()
    obs=list(cases())
    assert sha256(dump(obs).encode()).hexdigest()==Path('INPUTS.sha256').read_text().strip()
    items={a['seed']:a for a in obs}
    raw=json.loads(Path('raw.json').read_text())
    timing=json.loads(Path('timing.json').read_text())
    assert len(raw)==360 and len(set(tuple(q[:3]) for q in raw))==360
    powers={s:power(a['columns']) for s,a in items.items()}
    audit={};rels={};steps=[];max_degree=0;rank_checks=0;stored=0
    for a in obs:
        A=a['columns'];s=a['seed'];seed=a['history'][0]
        for kind in ('independent','mixture'):
            U={};cold={};W=[{} for _ in a[kind]]
            for x in a['history'][:8]:insert(U,x)
            base=len(U);old=base
            for j,x in enumerate(a[kind],1):
                V,m=cycle(A,x)
                for v in V:insert(U,v);insert(cold,v)
                assert act(V+[act(A,V[-1])],m)==0
                audit[s,kind,j]=[len(U)-old,len(U)-base,len(cold),m]
                old=len(U)
                if j==1:rels[s]=m
    for (s,kind,mode,tr),times in zip(raw,timing['times'],strict=True):
        a=items[s];A=a['columns'];valid={};cached={};B={};num=0
        assert len(tr)==13
        for j,(z,(wall,verify,oracle)) in enumerate(zip(tr,times,strict=True)):
            assert j==z['round']
            if not j:assert z['pairs']==[list(x) for x in zip(a['history'][:8],a['history'][1:])]
            for x,y in z['pairs']:
                assert 0<=x<1<<len(A) and act(A,x)==y
                insert(B,x);stored+=1
            assert len(B)==z['rank']
            if j:
                add,need,cold,m=audit[s,kind,j]
                num+=len(z['pairs'])
                assert z['v']==a[kind][j-1] and act(powers[s],z['v'])==z['y']
                assert z['relation']==m
                for b in cycle(A,z['v'])[0]:
                    assert not insert(B.copy(),b)
                if mode not in ('matrix','literal'):
                    assert len(z['pairs'])==add and num==need;rank_checks+=1
                if mode=='matrix':assert num==a['n']-tr[0]['rank']
                assert num>=need
                if z['formula'].get('poly'):
                    r=z['formula'];assert cycle(A,r['generator'])[1]==r['poly']
                    max_degree=max(max_degree,r['degree'])
            else:add=need=cold=0
            steps.append(dict(seed=s,family=a['family'],n=a['n'],kind=kind,arm=mode,j=j,
                calls=len(z['pairs']),minimum_new=add,minimum_so_far=need,cold_rank=cold,
                local=sum(z['work'].values()),check=z['check'],slots=z['slots'],rank=z['rank'],
                hit=int(z.get('formula',{}).get('hit',False)),degree=z.get('formula',{}).get('degree',0),
                solver_ns=wall,verify_ns=verify,oracle_ns=oracle))
    table('steps',steps)
    transfer=[]
    for s,x in items.items():
        for t,y in items.items():
            if s==t:continue
            p=rels[s];A=y['columns'];v=y['history'][0]
            ok,cost,local=validate(A,v,p,y['history'])
            # Direct vector evaluation and divisibility check are independent controls.
            b=0;z=v
            for j in range(p.bit_length()):
                if p>>j&1:b^=z
                z=act(A,z)
            assert ok==(b==0)
            assert cost==max(0,min(p.bit_length(),rels[t].bit_length())-9)
            if ok:assert cost==max(0,rels[t].bit_length()-9)
            transfer.append(dict(source=s,target=t,domain=x['family'],destination=y['family'],same=int(x['family']==y['family']),
                             source_degree=p.bit_length()-1,target_degree=rels[t].bit_length()-1,
                             valid=int(ok),identical=int(p==rels[t]),calls=cost,local=local,source_bits=hex(p),target_bits=hex(rels[t])))
    table('transfer',transfer)
    print('observations',stored,'answers',len(raw)*12,'query optimality equalities',rank_checks,'max degree',max_degree)
    for k in (0,1):
        L=[r for r in transfer if r['same']==k];print('same domain',k,len(L),{f:sum(r[f] for r in L) for f in ['valid','identical','calls','local']})
    print('input preparation ns',timing['build'])
if __name__=='__main__':main()

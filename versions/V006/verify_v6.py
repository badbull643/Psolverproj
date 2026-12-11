"""Independent bounded-search proof replay using exhaustive small dictionaries.
Verification intentionally more expensive; never used by the lazy solver.
"""
from collections import Counter,defaultdict
from itertools import combinations
from engine import maps,dictionary,bits,verify,endpoint,apply
from lazy import GOAL,solve
import json,random,time
from pathlib import Path
ROOT=Path(__file__).parent

def independent_matrix(t):
    rows=defaultdict(set);cols={}
    F=maps(t)
    for m in dictionary(t):
        r={GOAL} if endpoint(t,m) else set()
        for j,M in enumerate(F):
            p={0}
            for i in bits(m):
                counts=Counter(a|b for a in p for b in M[i]);p={a for a,n in counts.items() if n%2}
            r.update((j,q) for q in p^{m})
        cols[m]=r
        for x in r:rows[x].add(m)
    return cols,rows

def replay(t,result,matrix=None):
    if result['status']=='separated':
        return verify(t,result['certificate']) and set(result['seed'])<=set(result['certificate']) and len(result['certificate'])<=result['bound'],0
    if result['status']!='excluded-within-bound':return False,0
    cols,rows=matrix or independent_matrix(t);proof={frozenset(x['support']):x for x in result['dead']};checked=set();root=frozenset(result['seed']);k=result['bound']
    if len(proof)!=len(result['dead']):return False,0
    def visit(S):
        if S in checked:return True
        if S not in proof or len(S)>k or any(m not in cols for m in S):return False
        p=proof[S];R={GOAL}
        for m in S:R^=cols[m]
        if not R:return False
        if p['kind']=='bound':
            if len(S)!=k or p['row'] is not None or p['children']:return False
        elif p['kind']=='row':
            if len(S)>=k or p['row'] is None:return False
            r=tuple(p['row']);ch=p['children']
            if r not in R or len(set(ch))!=len(ch) or set(ch)!=rows[r]-S:return False
            if not all(visit(S|{m}) for m in ch):return False
        else:return False
        checked.add(S);return True
    return visit(root) and len(checked)==len(proof),len(checked)

def test():
    rng=random.Random(63100);cases=checks=negative=positive=nodes=corrupt=deferred_nodes=0
    # Small random reversible systems; exact reference enumerates feature subsets.
    for i in range(90):
        n=rng.choice([3,4,5]);rules=[]
        for _ in range(rng.randint(1,4)):
            a=rng.randrange(n);others=[j for j in range(n) if j!=a];cs=rng.sample(others,rng.randint(0,min(2,len(others))));rules.append({str(a):[1<<a,sum(1<<j for j in cs)]})
        t=dict(id=f'T{i}',n=n,degree=2,rules=rules,start=rng.randrange(1<<n),target=rng.randrange(1<<n));matrix=independent_matrix(t);D=list(matrix[0]);k=rng.randint(1,4);S=() if i%2 else (rng.choice(D),)
        exact=False
        for d in range(len(S),k+1):
            for sub in combinations(D,d):
                if not set(S)<=set(sub):continue
                # Independent explicit state evaluation for reference.
                def val(x):return sum((m&x)==m for m in sub)%2
                if val(t['start'])==val(t['target']):continue
                if all(val(x)==val(apply(t,x,j)) for x in range(1<<n) for j in range(len(rules))):exact=True;break
            if exact:break
        r=solve(t,k,100000,10000000,seed=S);assert r['status']!='unknown' and (r['status']=='separated')==exact
        ok,c=replay(t,r,matrix);assert ok;nodes+=c;cases+=1
        deferred=solve(t,k,100000,10000000,seed=S,policy="deferred-goal");assert deferred["status"]==r["status"]
        ok,c=replay(t,deferred,matrix);assert ok;deferred_nodes+=c
        if exact:positive+=1
        else:
            negative+=1
            if r['dead']:
                bad=json.loads(json.dumps(r));bad['dead'].pop();assert not replay(t,bad,matrix)[0];corrupt+=1
    # Support cap is NOT unreachability or impossibility of a separator at larger degree/support.
    n=17;t=dict(id='long-parity',n=n,degree=1,start=0,target=1,rules=[{'0':[0,1],str(j):[0,1<<j]} for j in range(1,n)])
    r=solve(t,16);assert r['status']=='excluded-within-bound';ok,c=replay(t,r);assert ok;nodes+=c
    r2=solve(t,17);assert r2['status']=='separated' and len(r2['certificate'])==17
    # Deliberate cap cannot issue a certificate.
    assert solve(t,17,node_cap=1)['status']=='unknown'
    old=json.loads((ROOT/'v5_protocol.json').read_text());ts={t['id']:t for t in old['tasks']};out=json.loads((ROOT/'results.json').read_text());oldproof=0
    for item in out:
        for method,r in item['methods'].items():
            if method in ('small-row','first-row') and r['status']=='excluded-within-bound':
                ok,c=replay(ts[item['task']],r);assert ok;oldproof+=c
    result=dict(random_cases=cases,deferred_random_cases=cases,deferred_random_proof_nodes=deferred_nodes,random_positive=positive,random_excluded=negative,random_and_bound_proof_nodes=nodes,corrupted_proofs_rejected=corrupt,v5_proof_nodes=oldproof,long_parity_support=17,cap_unknown=True)
    (ROOT/'verification.json').write_text(json.dumps(result,indent=2)+'\n');print(result,flush=True)
if __name__=='__main__':test()

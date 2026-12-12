"""Independent V65 audit. No search engine, solver or reference imports."""
import csv, json, gzip
from pathlib import Path
from hashlib import sha256
from collections import Counter
from math import gcd,prod
from functools import reduce
from itertools import product
root=Path(__file__).resolve().parent
folder=root/'frozen'/'results65'
seal='273300113186c7e640400d7838df8e53469beb8b72b2b869b7fd694e9d38b177'
modes='mrv parts wait both each cut fixed direct guided ungated'.split()
def bits(m):return {i for i in range(m.bit_length()) if m&(1<<i)}
def read():
    return [json.loads(f.read_text()) for f in sorted(folder.glob('64*.json'))]
def logical(t,x):
    if not isinstance(t,list):return x[t]
    if t[0]=='~':return 1-logical(t[1],x)
    assert t[0] in ('|','^')
    a,b=[logical(v,x) for v in t[1:]]
    return max(a,b) if t[0]=='|' else int(a!=b)
def leaves(t):
    if isinstance(t,list):return set.union(*(leaves(v) for v in t[1:]))
    return {t}
def mod(S,r,E):
    _,m,h=r
    assert _=='mod' and type(m)==int and m>1 and len(h)==len(set.union(*E)|set(range(len(h)))) and all(type(v)==int for v in h)
    mass=lambda B:sum(h[i] for i in B)%m
    assert mass(S)!=0
    assert all(not mass(B) for B in E if B<=S)
def signed(S,z,E):
    assert len(z)==len(E) and all(type(u)==int for u in z)
    v=Counter()
    for w,B in zip(z,E):
        if w:
            assert B<=S
            for j in B:v[j]+=w
    assert dict(v)=={i:1 for i in S}
def prove(n,E,P,c):
    kind,proof=P;U=set(range(n))
    if kind=='yes':
        assert all(type(u)==int and 0<=u<len(E) for u in proof)
        assert Counter(i for j in proof for i in E[j])==Counter(U)
        return 'yes'
    if kind=='cap':
        assert proof is None
        return 'cap'
    if kind=='quad':
        # Monomials represented by the bit mask of their variables.
        poly=Counter()
        for i,j in proof:
            assert i in U and -1<=j<len(E)
            x=0 if j<0 else 1<<j
            poly[x]+=1
            for k,B in enumerate(E):
                if i in B and (j<0 or k==j or not (B&E[j])):
                    poly[x|1<<k]+=1
        assert {x for x,v in poly.items() if v%2}=={0}
        c['quad_rows']+=len(proof)
        return 'no'
    assert kind=='no'
    # Induct by size, proving each child before its parent, including cached negatives.
    done=set()
    for mask,r in sorted(proof.items(),key=lambda x:int(x[0]).bit_count()):
        S=frozenset(bits(int(mask)));assert S and S<=U
        c['rules']+=1
        if r[0]=='cut':
            i=r[1];assert i in S
            for B in E:
                if i in B and B<=S:assert S-B in done
        elif r[0]=='part':
            T=bits(r[1]);assert T and T<=S
            inside=[B for B in E if B<=S and B&T]
            assert all(B<=T for B in inside)
            assert not inside or len(T)%gcd(*(len(B) for B in inside))
        else:mod(S,r,E)
        done.add(S)
    assert frozenset(U) in done
    return 'no'
def audit():
    assert __debug__
    for manifest in ('FREEZE.sha256','SHA256SUMS.txt'):
        p=folder.parent/manifest
        if manifest.startswith('FREEZE'):assert sha256(p.read_bytes()).hexdigest()==seal
        for line in p.read_text().splitlines():
            h,f=line.split('  ',1);assert sha256((p.parent/f).read_bytes()).hexdigest()==h
    records=read()
    assert sha256(json.dumps([x[0] for x in records],sort_keys=True,separators=(',',':')).encode()).hexdigest()==(folder.parent/'INPUTS.sha256').read_text().strip()
    assert len(records)==48
    count=Counter();V={};score={};cuts={};DAG=Counter()
    for (t,f,i,s,(n,A)),r,times,lock in records:
        assert lock==seal and set(r['runs'])==set(modes) and s not in V
        U=set(range(n));E=list(map(bits,A));V[s]=set()
        assert all(B and B<=U for B in E)
        for m,(q,(P,D,c)) in r['runs'].items():
            y=prove(n,E,P,DAG)
            assert y==q['answer'] and q['proof']==P[0]
            count['arm_'+y]+=1
            if y!='cap':V[s].add(y)
            for S,h in D.get('partial',[]):mod(bits(S),h,E);count['partial']+=1
            if 'root' in D:
                z=D['root'];signed(U,z,E);count['root']+=1
                if 'cut' in D:
                    assert D['cut']==min(U,key=lambda a:(-sum(w%2 for w,B in zip(z,E) if a in B),sum(a in B for B in E),a))
            if 'child' in D:
                a,j,w=D['child'];assert a==D['cut'] and a in E[j]
                signed(U-E[j],w,E);count['child']+=1
            if 'term' in D:
                assert 'child' in D
                F=lambda a,b:logical(D['term'],{'a':a,'b':b})
                assert [F(a,b) for a,b in product((0,1),repeat=2)]==D['truth']
                assert F(0,0)==F(1,0)==0 and F(0,1)!=F(1,1)
                a,j=D['failure']
                # For either admissible term, the product discrepancy equals
                # the anchor times the parity of the conflicting other summands.
                assert z[j]%2 and sum(z[k] for k,B in enumerate(E) if a in B and k!=j and E[j]&B)%2
                count['term']+=1
            if m in ('direct','guided') and q['tried']:assert 'child' in D
            if m=='guided' and q['tried']:assert 'term' in D
            assert c['states']<=12000 and (y!='cap' or c['states']==12000)
            assert c['search']==sum(c.get(k,0) for k in 'index hit states scan branch xor init inspect entries flood'.split())
            assert q['extra']==sum(c.get(k,0) for k in 'remap modwork zops zinit zscan witness_check pivot round split terms probe gate_check build reduce extract'.split())
            assert q['work']==c['search']+q['extra']+q['trail_check']+q['verify']
            assert q['score']==max(q['work'],10**7 if y=='cap' else 0)
            score[t,m,s]=q['score'],y!='cap'
        for d in r['diagnostic']:
            if d['result']!='separator':continue
            z=r['runs']['guided'][1][1]['root'];O={j for j,B in enumerate(E) if d['row'] in B}
            J=sorted(leaves(d['expr']));assert set(J)<=O
            assert logical(d['expr'],{j:z[j]%2 for j in O})==1
            for u in O:assert logical(d['expr'],{j:int(j==u) for j in O})==0
            assert len(J)<=12
            # Use the multilinear expansion to classify the diagnostic.
            v=[logical(d['expr'],dict(zip(J,tup))) for tup in product((0,1),repeat=len(J))]
            for u in range(len(J)):
                for k in range(len(v)):
                    if k>>u&1:v[k]^=v[k^(1<<u)]
            idx=[j for j,w in enumerate(v) if w]
            assert (d['class']=='pair')==(len(idx)==1 and idx[0].bit_count()==2)
            count['diagnostic']+=1
        ref=r['reference']
        if ref['selection'] is not None:
            V[s].add(prove(n,E,['yes',ref['selection']],DAG));count['external_yes']+=1
        if ref['tutte'] is not None:
            X=bits(ref['tutte']);R=U-X;odd=0
            assert X<=U and all(len(B)==2 for B in E)
            while R:
                Q={next(iter(R))}
                while True:
                    T=Q.union(*(B for B in E if B<=R and Q&B))
                    if Q==T:break
                    Q=T
                odd+=len(Q)%2;R-=Q
            assert odd>len(X);V[s].add('no');count['tutte']+=1
        assert len(V[s])<=1
        if not V[s]:
            seed,P,c,fee=json.loads(gzip.decompress((root/'posthoc_640117.json.gz').read_bytes()))
            assert seed==s and prove(n,E,P,Counter())=='no';V[s].add('no');count['posthoc']+=1
        assert V[s]==({'yes'} if ref['highs']==0 else {'no'}) and ref['highs'] in (0,2)
    decisions={}
    for t in 'AB':
        C={};H={}
        for m in modes:
            vals=[v for (u,k,s),v in score.items() if t==u and k==m]
            assert len(vals)==24
            C[m]=prod(x for x,y in vals);H[m]=sum(y for x,y in vals)
        decisions[t]=dict(loss=C['guided']>C['mrv'],success=C['guided']<=C['wait'] and H['guided']>H['wait'])
    decisions['stop']=all(decisions[t]['loss'] for t in 'AB')
    decisions['replicated']=all(decisions[t]['success'] for t in 'AB')
    assert decisions==json.loads((folder/'decision.json').read_text())
    print('Independent checks passed',dict(count),dict(DAG),decisions)
if __name__=='__main__':audit()

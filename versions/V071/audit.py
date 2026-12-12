"""Independent direct answer families, optimal-depth recurrence and witness checks."""
import json,math
from pathlib import Path
from functools import lru_cache
from itertools import combinations,permutations,product
from collections import Counter
def read(f):return json.loads(Path(f+'.json').read_text())
def ones(n):
    while n:
        b=n&-n;yield b.bit_length()-1;n-=b
def candidates(kind,n):
    if kind=='pick':
        for j in range(n):yield 1<<j
    if kind=='match':
        for p in permutations(range(n)):yield sum(1<<(i*n+j) for i,j in enumerate(p))
    if kind=='path':
        for k in range(n-1):
            for P in permutations(range(1,n-1),k):
                P=(0,)+P+(n-1,)
                yield sum(1<<(i*n+j) for i,j in zip(P,P[1:]))
def stress_outputs(kind,n,m):
    # One representative for each allowed string. Other matching edges are unrestricted within a gadget.
    if kind=='pick':yield from candidates(kind,n);return
    for V in product(range(3),repeat=m):
        if kind=='match':
            yield sum(1<<((3*g+i)*n+3*g+(i+t)%3) for g,t in enumerate(V) for i in range(3))
        if kind=='path':
            yield sum((1<<((4*g)*n+4*g+t+1))|(1<<((4*g+t+1)*n+4*g+4)) for g,t in enumerate(V))
def verify():
    tasks=read('inputs');S=read('solutions');counts=Counter()
    for name,(kind,n,p,rows) in tasks.items():
        hard=name+':plain' not in S
        if hard:m=int(name.split('_')[-1])
        A=list(stress_outputs(kind,n,m) if hard else candidates(kind,n))
        R=[sum(1<<j for j,w in enumerate(A) if w&allowed==w) for x,allowed in rows]
        U=(1<<len(R))-1
        @lru_cache(None)
        def anygood(b):
            meet=-1
            for i in ones(b):
                meet&=R[i]
                if not meet:return False
            return True
        @lru_cache(None)
        def diff(b,z):
            q=0
            for i in ones(b):q|=rows[i][0]^z
            return q
        columns=[sum(1<<i for i,(x,_) in enumerate(rows) if x>>j&1) for j in range(p)]
        @lru_cache(None)
        def exact(b):
            if anygood(b):return 0
            least=p+1
            for a in set(b&c for c in columns):
                if a and a!=b:least=min(least,1+max(exact(a),exact(b^a)))
            return least
        if not hard:
            def feasible(I):
                blocks=[U]
                for j in I:
                    blocks=[c for b in blocks for c in (b&columns[j],b&~columns[j]) if c]
                return all(anygood(b) for b in blocks)
            fixed=next((k for k in range(p+1) if any(feasible(I) for I in combinations(range(p),k))),p+1)
            opt=exact(U)
            counts['independent_opt_states']+=exact.cache_info().currsize
            counts['main']+=1
            if opt<fixed:counts['adaptive_gain']+=1
            if opt>p:counts['impossible']+=1
            if opt==0:counts['constant']+=1
            if opt<=p:
                counts['tree_sum']+=opt;counts['fixed_sum']+=fixed
                assert opt<=fixed<=2**opt-1
        else:
            opt=m;counts['stress']+=1
            assert all(anygood((1<<x)|(1<<y)) for x,y in combinations(range(len(rows)),2))
            # Prove a lower bound from a centre disjoint from every actual row.
            z=sum(1<<j for j,c in enumerate(columns) if c.bit_count()*2>len(rows))
            assert z not in [x for x,_ in rows]
            assert len({x^z for x,_ in rows})==len(rows) and all((x^z).bit_count()==1 for x,_ in rows)
            bad=[sum(1<<i for i in I) for I in combinations(range(len(rows)),3) if not anygood(sum(1<<i for i in I))]
            assert len(bad)==m and sum(bad)==sum(set(1<<i for b in bad for i in ones(b)))
            counts['blind_triples']+=len(bad)
        for key,((tag,r),cert,C) in S.items():
            if not key.startswith(name+':'):continue
            arm=key.split(':')[1]
            if tag=='no':
                assert opt>p and fixed>p and not anygood(r) and not diff(r,rows[next(ones(r))][0])
            elif tag=='fixed':
                bits,L=r;assert bits.bit_count()==fixed
                for x,G in rows:
                    w=dict(L)[x&bits];assert w in A and not w&~G
                for b,d in cert:
                    assert not anygood(b) and d==diff(b,rows[next(ones(b))][0])
                    if arm!='block':assert all(anygood(b^(1<<i)) for i in ones(b))
                    assert d&bits
                    counts['clauses']+=1
            else:
                def walk(a,b):
                    assert b
                    if len(a)==1:
                        w=a[0];assert all(not w&~rows[i][1] for i in ones(b))
                        if hard and kind=='match':
                            E=[divmod(j,n) for j in ones(w)]
                            assert sorted(i for i,j in E)==sorted(j for i,j in E)==list(range(n))
                        else:assert w in A
                        return 0
                    j,L,H=a
                    return 1+max(walk(L,b&~columns[j]),walk(H,b&columns[j]))
                assert walk(r,U)==opt
                for B,z,parts in cert:
                    used=0;counts['packs']+=1
                    for b,d in parts:
                        assert b&B==b and not anygood(b) and diff(b,z)==d and not used&d
                        assert all(anygood(b^(1<<i)) for i in ones(b))
                        used|=d;counts['parts']+=1
                    if not hard:assert len(parts)<=exact(B)
            counts['runs']+=1
        exact.cache_clear();anygood.cache_clear();diff.cache_clear()
    return counts
def blockers():
    # Mark all edge masks supporting an answer, then all maximal failing ones.
    out=[]
    for kind,N in [('match',range(1,5)),('path',range(2,6))]:
        for n in N:
            A=list(candidates(kind,n));E=sorted(set(i for a in A for i in ones(a)))
            L=[sum(1<<j for j,i in enumerate(E) if a>>i&1) for a in A]
            size=1<<len(E);bad=[]
            ok=[any((a&S)==a for a in L) for S in range(size)]
            for S in range(size):
                D=(size-1)^S
                if not ok[S] and all(ok[S|(1<<b)] for b in ones(D)):bad.append(D.bit_count())
            bound=(n+(kind=='match'))**2//4
            assert max(bad)==bound
            out.append([kind,n,size,len(bad),bound])
    return out
if __name__=='__main__':
    d={'audit':dict(verify()),'blockers':blockers()}
    print(d)
    Path('audit.json').write_text(json.dumps(d,sort_keys=True)+'\n')

"""Independent count reference: enumerate original local assignments, join boundary signatures;
for reachability use original local DFS and verify nonaffine pair counts analytically.
"""
from count import *
from verify import recode,span_f2
from freeze import mix_rows
from collections import Counter
from itertools import product,combinations
import random

def support(t,r):
    if t['family']=='integer':return {i for i,v in enumerate(r[:-1]) if v}
    return {i for j,m in enumerate(t['terms']) if r>>j&1 for i in range(t['n']) if m>>i&1}

def split(n,edges):
    gs=[{i} for i in range(n)]
    for e in edges:
        hit=[g for g in gs if g&e]
        if hit:
            gs=[g for g in gs if not g&e]+[set.union(*hit)]
    return [sorted(g) for g in gs]

def reference(t):
    n=t['n'];f=t['family'];rows=t['original']
    if f=='reach':
        # Coupled tasks intentionally small; independent original coordinate groups are enumerated via DFS.
        gs=split(n,[set(i for i in range(n) if (e|g)>>i&1) for e,g,v in rows]);z=1;states=0
        for vs in gs:
            m=sum(1<<i for i in vs);a=[(e,g,v) for e,g,v in rows if e&m];assert all(not (e|g)&~m for e,g,v in a);s=t['start']&m;seen={s};stack=[s]
            while stack:
                x=stack.pop()
                for e,g,v in a:
                    if sum((x>>i&1)*(g>>i&1) for i in vs)%2==v and x^e not in seen:seen.add(x^e);stack.append(x^e)
            states+=len(seen);z*=len(seen)
        if t['kind']=='independent':
            # Each locked pair has exactly 3 states, all remaining bits independently toggleable.
            k=3+(int(t['id'][-2:])-1)%2;w=n//k;assert z==(3*(2**(w-2)))**k
        return z,states
    cross=rows[-1:] if t['kind']=='coupled' else [];local=rows[:-1] if cross else rows;gs=split(n,[support(t,r) for r in local]);boundary=set.union(*(support(t,r) for r in cross)) if cross else set();counts=[];work=0
    def sat(r,x):
        if f=='integer':return sum(a*x[i] for i,a in enumerate(r[:-1]) if a)==r[-1]
        return sum(all(x[i] for i in range(n) if m>>i&1) for j,m in enumerate(t['terms']) if r>>j&1)%2==0
    for vs in gs:
        rr=[r for r in local if support(t,r)&set(vs)];assert all(support(t,r)<=set(vs) for r in rr);keys=sorted(boundary&set(vs));freq=Counter()
        for vals in product(range(t.get('bound',1)+1),repeat=len(vs)):
            work+=1;x=dict(zip(vs,vals));assert not any(not support(t,r) and not sat(r,x) for r in rr)
            if all(sat(r,x) for r in rr):freq[tuple((i,x[i]) for i in keys)]+=1
        counts.append(freq)
    if any(not support(t,r) and not sat(r,{}) for r in local):return 0,work
    z=0
    for a in product(*(list(freq.items()) for freq in counts)):
        x=dict(p for key,v in a for p in key);w=1
        for key,v in a:w*=v
        if all(sat(r,x) for r in cross):z+=w
    return z,work

def small_tests():
    r=random.Random(859911);checks=0;systems=0;span_checks=0
    for f in ('integer','boolean','reach'):
        for i in range(80):
            n=r.randrange(2,8);t=dict(id='test',family=f,n=n,kind='random')
            if f=='integer':
                a=[[r.randrange(-3,4) for _ in range(n)]+[r.randrange(-5,6)] for _ in range(r.randrange(2,5))];t.update(original=a,mixed=mix_rows(a,r,'Z'),bound=2)
                truth=sum(all(sum(a*v for a,v in zip(row[:-1],x))==row[-1] for row in t['mixed']) for x in product(range(3),repeat=n))
            elif f=='boolean':
                terms=[0]+[1<<j for j in range(n)]+[(1<<j)|(1<<k) for j,k in combinations(range(n),2)];a=[r.getrandbits(len(terms)) for _ in range(r.randrange(2,5))];t.update(original=a,mixed=mix_rows(a,r,'F2'),terms=terms)
                truth=sum(all(sum(x&m==m for j,m in enumerate(terms) if row>>j&1)%2==0 for row in t['mixed']) for x in range(1<<n))
            else:
                a=[[r.getrandbits(n),r.getrandbits(n),r.randrange(2)] for _ in range(r.randrange(1,n+4))];s=r.getrandbits(n);ma,ms,_=recode(a,s,0,[r.sample(range(n),2) for _ in range(4*n)]);t.update(original=a,mixed=ma,start=ms)
                seen={ms};stack=[ms]
                while stack:
                    x=stack.pop()
                    for e,g,v in ma:
                        if (g&x).bit_count()%2==v and x^e not in seen:seen.add(x^e);stack.append(x^e)
                truth=len(seen);ch,ids,_=enabled_span(ma,ms);trans=ch.transform([ma[j] for j in ids],ms);rank=full_span_reachable(trans);assert 2**rank<=truth;span_checks+=1
            for mode in ('global','factor'):
                z=run_count(t,mode,'mixed',100000);assert z['count']==truth,(t,z,truth);checks+=1
            systems+=1
    return dict(systems=systems,count_comparisons=checks,full_span_lower_bound_checks=span_checks)

if __name__=='__main__':
    pr=json.loads((P/'count_protocol.json').read_text());rs=json.loads((P/'count_results.json').read_text());expected={};work=0
    import sympy as S
    for t in pr['tasks']:
        if t['family']=='integer':
            def rr(A):return tuple(tuple(r) for r in S.Matrix(A).rref()[0].tolist() if any(r))
            assert rr(t['mixed'])==rr(t['original'])
        elif t['family']=='boolean':
            a,r=span_f2(t['original']);b,s=span_f2(t['mixed']);assert r==s and all(a(v) for v in t['mixed']) and all(b(v) for v in t['original'])
        else:assert recode(t['original'],0,0,t['coordinate_ops'])[0]==t['mixed']
        z,w=reference(t);expected[t['id']]=z;work+=w
    done=0
    for z in rs:
        if z['count'] is not None:assert z['count']==expected[z['task']],z;done+=1
    out={'fresh_reference_counts':expected,'independent_reference_assignments_or_states':work,'decisive_count_records_checked':done,'small':small_tests()};(P/'count_verification.json').write_text(json.dumps(out,indent=2)+'\n');print(json.dumps(out,indent=2))

"""Reusable polynomial concepts, obstruction-driven composition, exact replay. Python stdlib."""
from conservation_base import *
from random import Random
from time import perf_counter
import json

def xorall(ps):
    z=ZERO
    for p in ps:z^=p
    return z

def subst(p,rule):
    ans=ZERO
    for m in p:
        v=ONE
        for i in bits(m):v=mul(v,rule.outputs[i])
        ans^=v
    return ans

def signature(fs,x):return sum(ev(p,x)<<i for i,p in enumerate(fs))
def combine(fs,c):return xorall(fs[i] for i in bits(c))

def isolate(support,q):
    """Find a monomial in q signature bits with odd parity on nonempty even support."""
    assert support and len(support)%2==0
    orig=set(support);cur=set(support);selected=[]
    while len(cur)>1:
        for j in range(q):
            one={x for x in cur if x&(1<<j)};zero=cur-one
            if one and zero:break
        else:raise AssertionError('distinct signatures must split')
        take=one if len(one)<=len(zero) else zero
        selected.append(j);cur=take
    mask=sum(1<<j for j in selected)
    for m in range(1<<len(selected)):
        subset=sum(1<<j for k,j in enumerate(selected) if m&(1<<k))
        if sum(x&subset==subset for x in orig)%2:
            assert subset and subset.bit_count()<=len(orig).bit_length()-1
            return subset
    raise AssertionError('isolating cube has odd sum')

def direct(rules,fs):
    b=Basis();terms=0
    for r in rules:
        rows={}
        for i,p in enumerate(fs):
            v=mul(r.guard,subst(p,r)^p);terms+=len(v)
            for m in v:rows[m]=rows.get(m,0)^(1<<i)
        for v in rows.values():b.add(v)
    return b,terms

def query_direct(b,fs,s,t):
    c,_=b.separate(signature(fs,s)^signature(fs,t))
    return None if c is None else combine(fs,c)

class Adaptive:
    def __init__(self,rules,fs):
        self.rules=rules;self.fs=list(fs);self.edges=[];self.cache={};self.checks=0;self.generated=[]
    def query(self,s,t,primitive,allow=True,max_features=100):
        while True:
            fs=self.fs;delta=signature(fs,s)^signature(fs,t);b=Basis()
            for k,(j,x,y) in enumerate(self.edges):b.add(signature(fs,x)^signature(fs,y),1<<k)
            while True:
                c,tag=b.separate(delta)
                if c is None:break
                p=combine(fs,c)
                for j,r in enumerate(self.rules):
                    self.checks+=1
                    if (j,p) not in self.cache:self.cache[j,p]=mul(r.guard,subst(p,r)^p)
                    v=self.cache[j,p]
                    if v:
                        x=min(v,key=lambda m:(m.bit_count(),m));y=r.apply(x)
                        assert r.enabled(x) and ev(p,x)!=ev(p,y)
                        assert b.add(signature(fs,x)^signature(fs,y),1<<len(self.edges))
                        self.edges.append((j,x,y));break
                else:
                    assert verify_separator(self.rules,s,t,p)
                    return dict(status='PROVED',poly=sorted(p))
            cert=[self.edges[k] for k in bits(tag)]
            assert all(self.rules[j].enabled(x) and self.rules[j].apply(x)==y for j,x,y in cert)
            v=delta;states=[s,t]
            for j,x,y in cert:v^=signature(fs,x)^signature(fs,y);states.extend([x,y])
            assert v==0
            support=set()
            for x in states:
                u=signature(primitive,x)
                if u in support:support.remove(u)
                else:support.add(u)
            if not support or not allow:
                return dict(status='NO_SEPARATOR_IN_COMPOSITION' if not support else 'NO_SEPARATOR_IN_SELECTED',cert=cert)
            if len(fs)>=max_features:return dict(status='OPEN_LIMIT')
            m=isolate(support,len(primitive));p=ONE
            for j in bits(m):p=mul(p,primitive[j])
            assert p not in fs and sum(ev(p,x) for x in states)%2
            self.generated.append(dict(product=m,poly=sorted(p),support=sorted(support),certificate=cert,source=s,target=t))
            fs.append(p)

def module_rules(n,off,sz,terms):
    out=[]
    for i in range(off+1,off+sz):
        u=list(identity(n));u[i]^=ONE;u[off]^=frozenset(m^(1<<i) for m in terms if m&(1<<i));out.append(Rule(tuple(u)))
    return out

def build(seed,sz):
    rng=Random(seed);n=3*sz;train=[];concepts=[];hidden=[];training_seconds=0.;training_columns=0
    for off in range(0,n,sz):
        opts=[m for m in features(sz,2) if m.bit_count()==2 and not m&1]
        terms=rng.sample(opts,min(2,len(opts)));local=module_rules(sz,0,sz,terms);fs=tuple(frozenset({m}) for m in features(sz,2))
        start=perf_counter();b,_=direct(local,fs);p=query_direct(b,fs,0,1);training_seconds+=perf_counter()-start
        assert p is not None and verify_separator(local,0,1,p);training_columns+=len(fs)*len(local)
        # Freeze the discovered expression before constructing held-out queries.
        concepts.append(frozenset(m<<off for m in p));hidden.append(frozenset(m<<off for m in terms));train+=module_rules(n,off,sz,hidden[-1])
    return n,train,concepts,hidden,training_seconds,training_columns

def holdout_rules(n,sz,train,hidden,pairs):
    rules=list(train)
    for a,b in pairs:
        i,j=a*sz,b*sz;u=list(identity(n));u[i]=frozenset({1<<j})^hidden[a]^hidden[b];u[j]=frozenset({1<<i})^hidden[a]^hidden[b];rules.append(Rule(tuple(u)))
    return rules

def main():
    rng=Random(221033);isolation_tests=0
    for q in range(1,9):
        for _ in range(100):
            support=set(rng.sample(range(1<<q),2*rng.randint(1,1<<(q-1))));m=isolate(support,q)
            assert sum(x&m==m for x in support)%2 and m.bit_count()<=len(support).bit_length()-1;isolation_tests+=1
    print('isolation checks',isolation_tests,flush=True)
    rows=[];independent=0
    for seed,sz in [(701,3),(702,4),(703,4)]:
        n,train,concepts,hidden,training_seconds,training_columns=build(seed,sz)
        for name,pairs in [('path',[(0,1),(1,2)]),('pair',[(0,1)])]:
            rules=holdout_rules(n,sz,train,hidden,pairs);fs=tuple(frozenset({m}) for m in features(n,4));start=perf_counter();cold,terms=direct(rules,fs);cold_build=perf_counter()-start
            # Fixed query policy: all pairs of different latent values, with randomized nuisance states.
            cases=[];r=Random(seed+len(pairs));states={}
            for a in range(8):
                x=r.randrange(1<<n)
                for j,p in enumerate(concepts):
                    if ev(p,x)!=((a>>j)&1):x^=1<<(j*sz)
                assert signature(concepts,x)==a;states[a]=x
            for a,b in combinations(range(8),2):
                expected=(a.bit_count()!=b.bit_count()) if name=='path' else ((a&3).bit_count()!=(b&3).bit_count() or (a>>2)!=(b>>2))
                cases.append((states[a],states[b],expected))
            r.shuffle(cases)
            # Direct cold baseline amortises one compiled basis across all queries.
            start=perf_counter();cp=[query_direct(cold,fs,s,t) for s,t,e in cases];cold_query=perf_counter()-start
            assert all((p is not None)==e for p,(_,_,e) in zip(cp,cases))
            # Unguided all products of learned concepts: 7 features.
            allfs=[]
            for m in range(1,8):
                p=ONE
                for j in bits(m):p=mul(p,concepts[j])
                allfs.append(p)
            start=perf_counter();bb,_=direct(rules,allfs);allp=[query_direct(bb,allfs,s,t) for s,t,e in cases];all_seconds=perf_counter()-start
            assert all((p is not None)==e for p,(_,_,e) in zip(allp,cases))
            # Compositions generated on demand from concrete span obstructions.
            ad=Adaptive(rules,concepts);start=perf_counter();got=[ad.query(s,t,concepts) for s,t,e in cases];adaptive_seconds=perf_counter()-start
            assert all((g['status']=='PROVED')==e and g['status']!='OPEN_LIMIT' for g,(_,_,e) in zip(got,cases))
            # independent explicit BFS for every source, using all original concrete transitions
            start=perf_counter();adj=[[rule.apply(x) for rule in rules if rule.enabled(x)] for x in range(1<<n)]
            for (s,t,e),g,p in zip(cases,got,cp):
                seen={s};stack=[s]
                while stack:
                    for y in adj[stack.pop()]:
                        if y not in seen:seen.add(y);stack.append(y)
                assert (t not in seen)==e
                if g['status']=='PROVED':
                    pol=frozenset(g['poly']);assert ev(pol,s)!=ev(pol,t) and all(ev(pol,x)==ev(pol,y) for x in range(1<<n) for y in adj[x])
                independent+=1
            bfs_seconds=perf_counter()-start
            row=dict(seed=seed,n=n,system=name,queries=len(cases),positive=sum(e for s,t,e in cases),training_seconds=training_seconds,training_columns=training_columns,learned=[sorted(p) for p in concepts],cold_features=len(fs),cold_columns=len(fs)*len(rules),cold_terms=terms,cold_build_seconds=cold_build,cold_query_seconds=cold_query,all_composed_seconds=all_seconds,adaptive_seconds=adaptive_seconds,adaptive_checks=ad.checks,adaptive_cached_checks=len(ad.cache),adaptive_edges=len(ad.edges),adaptive_features=len(ad.fs),generated=ad.generated,bfs_seconds=bfs_seconds,cases=[dict(s=s,t=t,unreachable=e,result=g,cold_poly=None if p is None else sorted(p)) for (s,t,e),g,p in zip(cases,got,cp)])
            rows.append(row);print('transfer',seed,n,name,'positive',row['positive'],'generated',len(ad.generated),'cold',round(cold_build+cold_query,5),'adaptive',round(adaptive_seconds,5),'all',round(all_seconds,5),flush=True)
    with open('results.json','w') as f:json.dump(dict(isolation_tests=isolation_tests,independent_bfs_queries=independent,rows=rows),f,indent=2)
    print('PASS',independent,'BFS queries',flush=True)
if __name__=='__main__':main()

"""Bounded recursive generation and bit-parallel observations. No algebraic labels."""
import json
from pathlib import Path
from functools import lru_cache
from itertools import product,permutations,combinations
from collections import Counter
from lab import Arena,raw,make
from concept import evaluate
from verdicts import judge,allsets,small

def load_c1(a):
    return a.unpack(json.loads(Path(__file__).with_name('C1.json').read_text())).args[1]

def generate(a,c1,limit=4):
    # Extract the term constructor from the saved predicate. Allow fresh variables.
    def walk(b):
        yield b
        for t in b.args:
            yield from walk(t)
    seed=next(t for t in walk(c1) if len(t.args)==2 and all(x.kind=='atom' for x in t.args))
    op=seed.op
    names=[t.atom for t in seed.args]+['z']
    atoms=[a.atom(x) for x in names]
    uses={x:frozenset([x.atom]) for x in atoms}
    height={x:0 for x in atoms}
    terms=[atoms]
    eqs=[]
    for cost in range(limit+1):
        if cost:
            terms.append([])
            for j in range(cost):
                for l,r in product(terms[j],terms[cost-1-j]):
                    node=a.call(op,l,r)
                    uses[node]=uses[l]|uses[r]
                    height[node]=1+max(height[l],height[r])
                    terms[-1].append(node)
        eqs.append([])
        for i in range(cost//2+1):
            j=cost-i
            pairs=combinations(terms[i],2) if i==j else product(terms[i],terms[j])
            for l,r in pairs:
                eqs[-1].append((l,r))
    def equations():
        for cost,group in enumerate(eqs):
            for pair in group:
                yield cost,(pair,)
        for cost in range(min(2,limit)+1):
            for i in range(cost//2+1):
                j=cost-i
                for pair in (combinations(eqs[i],2) if i==j else product(eqs[i],eqs[j])):
                    yield cost,pair
    for cost,eq in equations():
        flat=[t for pair in eq for t in pair]
        variables=list(dict.fromkeys(x.atom for t in flat for x in walk(t) if x.kind=='atom'))
        # Every assignment of variable names occurs. Keep first occurrence naming.
        if variables!=names[:len(variables)]:
            continue
        h=max(height[t] for t in flat)
        body=[a.call('=',*pair) for pair in eq]
        body=body[0] if len(body)==1 else a.call('and',*body)
        prefixes=[tuple(('A',v) for v in variables)]
        if cost<=2:
            for order in permutations(variables):
                for q in product('AE',repeat=len(order)):
                    if 'E' not in q:
                        continue
                    if any(q[i]==q[i+1] and order[i]>order[i+1] for i in range(len(order)-1)):
                        continue
                    prefixes.append(tuple(zip(q,order)))
        for prefix in prefixes:
            node=body
            for quant,v in reversed(prefix):
                node=a.call(quant,a.atom(v),node)
            yield node,(cost,len(eq),len(variables),h)

def packed(tables):
    """One bit per table. For each assignment, each term is a partition by value."""
    n=len(tables[0])
    full=(1<<len(tables))-1
    cells={(i,j):tuple(sum(1<<k for k,t in enumerate(tables) if t[i][j]==v)
                       for v in range(n)) for i,j in product(range(n),repeat=2)}
    @lru_cache(16000)
    def variables(t):
        if t.kind=='atom':
            return (t.atom,)
        return tuple(sorted(set().union(*(variables(x) for x in t.args))))
    @lru_cache(26000)
    def term(t,vals):
        if t.kind=='atom':
            return tuple(full if i==vals[0] else 0 for i in range(n))
        env=dict(zip(variables(t),vals))
        left,right=[term(c,tuple(env[x] for x in variables(c))) for c in t.args]
        out=[0]*n
        for i,u in enumerate(left):
            if u:
                for j,v in enumerate(right):
                    mask=u&v
                    if mask:
                        for z,bit in enumerate(cells[i,j]):
                            out[z]|=mask&bit
        return tuple(out)
    @lru_cache(16000)
    def equality(t):
        result={}
        for vs in product(range(n),repeat=len(variables(t))):
            env=dict(zip(variables(t),vs))
            x,y=[term(c,tuple(env[v] for v in variables(c))) for c in t.args]
            result[vs]=sum(l&r for l,r in zip(x,y))
        return result
    def compute(t):
        order=[]
        while t.op in ('A','E'):
            v,body=t.args
            order.append((t.op,v.atom))
            t=body
        env={}
        eqs=[(variables(x),equality(x)) for x in (t.args if t.op=='and' else [t])]
        def rec(i):
            if i==len(order):
                m=full
                for names,rows in eqs:
                    m&=rows[tuple(env[v] for v in names)]
                return m
            q,v=order[i]
            acc=full if q=='A' else 0
            for k in range(n):
                env[v]=k
                if q=='A':
                    acc&=rec(i+1)
                    if not acc:break
                else:
                    acc|=rec(i+1)
                    if acc==full:break
            return acc
        return rec(0)
    return compute

def requests(c1,tables):
    # Whole verdict discrepancies. Analyse each direction separately.
    failures=[0,0]
    for i,f in enumerate(tables):
        for c in allsets(f):
            truth=judge(c)
            prediction=evaluate(c1,c)
            if truth!=prediction:
                failures[int(truth)]|=1<<i
    return failures

def synthesize():
    a=Arena()
    c1=load_c1(a)
    tables=list(small())
    bad=requests(c1,tables)
    print('violating tables',*[b.bit_count() for b in bad],flush=True)
    score=packed(tables)
    groups=[{},{}]
    counts=Counter()
    for node,info in generate(a,c1):
        counts[info]+=1
        mask=score(node)
        if mask:
            for fail,bank in zip(bad,groups):
                if mask&fail:continue
                bank.setdefault(mask,[]).append((info,node))
    print('formulae',sum(counts.values()),'classes',list(map(len,groups)))
    result=[]
    for fail,bank in zip(bad,groups):
        allrows=[]
        for mask,items in bank.items():
            for info,node in items:
                allrows.append((mask.bit_count(),info,node,mask))
        allrows.sort(key=lambda r:(-r[0],r[1]))
        print('survivors',len(allrows),'leaders',[(k,raw(t)) for k,i,t,m in allrows[:5]])
        print('flat',next(((k,raw(t)) for k,i,t,m in allrows if i[2]<=2 and i[3]<=1),None))
        ids={}
        result.append(dict(bad=fail.bit_count(),rows=[[k,i,raw(t),ids.setdefault(m,len(ids))] for k,i,t,m in allrows]))
    return dict(counts=[[i,n] for i,n in counts.items()],directions=result)
if __name__=='__main__':
    from learn_concept import save
    save('growth.json',synthesize())

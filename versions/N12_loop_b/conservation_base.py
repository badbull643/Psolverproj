"""Exact Boolean polynomial conservation synthesis. No external dependencies."""
from itertools import combinations
from dataclasses import dataclass
ZERO=frozenset(); ONE=frozenset({0})
def mul(a,b):
    out=set()
    for i in a:
        for j in b:
            k=i|j
            if k in out: out.remove(k)
            else: out.add(k)
    return frozenset(out)
def ev(p,x): return sum((m&x)==m for m in p)&1
def dot(a,b): return (a&b).bit_count()&1
def bits(a):
    while a:
        b=a&-a; yield b.bit_length()-1; a^=b

def features(n,d): return tuple(sum(1<<i for i in c) for j in range(1,d+1) for c in combinations(range(n),j))
def lift(ms,x): return sum(1<<i for i,m in enumerate(ms) if m&x==m)
@dataclass(frozen=True)
class Rule:
    outputs: tuple
    guard: frozenset=ONE
    def enabled(self,x): return ev(self.guard,x)
    def apply(self,x): return sum(ev(p,x)<<i for i,p in enumerate(self.outputs))
def identity(n): return tuple(frozenset({1<<i}) for i in range(n))
def compile_rule(rule,ms):
    cols=[]
    for m in ms:
        p=ONE
        for i in bits(m): p=mul(p,rule.outputs[i])
        cols.append(mul(rule.guard,p^frozenset({m})))
    return tuple(cols)
def residual(cols,c):
    p=ZERO
    for i in bits(c): p=p^cols[i]
    return p
class Basis:
    def __init__(self): self.rows={}
    def reduce(self,v,tag=0):
        for i in sorted(self.rows,reverse=True):
            if (v>>i)&1:
                row,orig=self.rows[i]; v^=row; tag^=orig
        return v,tag
    def add(self,v,tag=0):
        v,tag=self.reduce(v,tag)
        if not v: return False
        self.rows[v.bit_length()-1]=(v,tag); return True
    def separate(self,target):
        r,tag=self.reduce(target)
        if not r: return None,tag
        c=r&-r
        for i in sorted(self.rows):
            if dot(self.rows[i][0],c): c^=1<<i
        assert dot(c,target) and all(not dot(c,row) for row,_ in self.rows.values())
        return c,0
def synth(n,d,rules,s,t):
    ms=features(n,d); delta=lift(ms,s)^lift(ms,t)
    cols=[compile_rule(rule,ms) for rule in rules]
    basis=Basis(); trace=[]; checks=terms=0; rounds=0
    while True:
        c,tag=basis.separate(delta)
        if c is None:
            witnesses=[trace[i] for i in bits(tag)]
            assert verify_no_separator(ms,rules,s,t,witnesses)
            return dict(status='NO_CONSERVATION_SEPARATOR',degree=d,features=len(ms),rank=len(basis.rows),rounds=rounds,rule_checks=checks,residual_column_terms=terms,compiled_terms=sum(len(p) for col in cols for p in col),witnesses=witnesses,trace=trace)
        rounds+=1
        for j,col in enumerate(cols):
            checks+=1; terms+=sum(len(col[i]) for i in bits(c))
            p=residual(col,c)
            if p:
                x=min(p,key=lambda m:(m.bit_count(),m)); rule=rules[j]
                assert rule.enabled(x); y=rule.apply(x)
                row=lift(ms,x)^lift(ms,y); assert dot(row,c)
                assert basis.add(row,1<<len(trace)); trace.append((j,x,y))
                break
        else:
            poly=frozenset(ms[i] for i in bits(c))
            assert verify_separator(rules,s,t,poly)
            return dict(status='PROVED_UNREACHABLE',degree=d,features=len(ms),rank=len(basis.rows),rounds=rounds,rule_checks=checks,residual_column_terms=terms,compiled_terms=sum(len(p) for col in cols for p in col),polynomial=sorted(poly),trace=trace)
def verify_separator(rules,s,t,p):
    if ev(p,s)==ev(p,t): return False
    for rule in rules:
        q=ZERO
        for m in p:
            term=ONE
            for i in bits(m): term=mul(term,rule.outputs[i])
            q=q^term
        if mul(rule.guard,q^p): return False
    return True
def verify_no_separator(ms,rules,s,t,witnesses):
    v=lift(ms,s)^lift(ms,t)
    for j,x,y in witnesses:
        if not rules[j].enabled(x) or rules[j].apply(x)!=y: return False
        v^=lift(ms,x)^lift(ms,y)
    return v==0
def concrete_basis(n,d,rules):
    ms=features(n,d); b=Basis()
    for x in range(1<<n):
        for rule in rules:
            if rule.enabled(x): b.add(lift(ms,x)^lift(ms,rule.apply(x)))
    return b
def compiled_basis(n,d,rules):
    ms=features(n,d); b=Basis()
    for rule in rules:
        rows={}
        for j,p in enumerate(compile_rule(rule,ms)):
            for m in p: rows[m]=rows.get(m,0)^(1<<j)
        for v in rows.values(): b.add(v)
    return b

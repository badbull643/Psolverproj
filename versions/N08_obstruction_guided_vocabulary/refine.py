"""Certified feature selection with two exact finite oracles. Python standard library only."""
from conservation_base import *
from collections import deque
from functools import lru_cache

def minimum_hit(cuts,costs):
    """Exact weighted hitting set via branching on an uncovered cut."""
    cuts=tuple(sorted(set(cuts),key=lambda x:(x.bit_count(),x)))
    if 0 in cuts:return None,0
    # Remove supersets: hitting a smaller set suffices.
    reduced=[]
    for c in cuts:
        if not any(c&a==a for a in reduced):reduced.append(c)
    nodes=0
    @lru_cache(None)
    def search(remaining):
        nonlocal nodes
        nodes+=1
        if not remaining:return (0,0)
        c=min(remaining,key=lambda x:(x.bit_count(),x))
        best=None
        for i in bits(c):
            b=1<<i
            cost,mask=search(tuple(a for a in remaining if not a&b))
            v=(cost+costs[i],mask|b)
            if best is None or v<best:best=v
        return best
    return search(tuple(reduced))[1],nodes

def optimise(oracle,costs):
    assert all(c>0 for c in costs)
    cuts=[]; trace=[]; nodes=0
    while True:
        mask,n=minimum_hit(cuts,costs);nodes+=n
        assert mask is not None
        result=oracle(mask)
        trace.append(dict(mask=mask,**result))
        if result['ok']:
            return dict(status='PROVED_UNREACHABLE',mask=mask,cost=sum(costs[i] for i in bits(mask)),cuts=cuts,trace=trace,optimizer_nodes=nodes)
        cut=result['cut'];assert not mask&cut
        if not cut:return dict(status='NO_SEPARATOR_IN_POOL',cuts=cuts+[0],trace=trace,optimizer_nodes=nodes)
        cuts.append(cut)

class ConservationOracle:
    def __init__(self,rules,s,t,base,pool):
        self.rules,self.s,self.t=rules,s,t
        self.base,self.pool=tuple(base),tuple(pool)
        assert len(set(self.base+self.pool))==len(self.base+self.pool)
        self.ms=self.base+self.pool;self.b=len(base);self.fixed=(1<<self.b)-1
        self.delta=lift(self.ms,s)^lift(self.ms,t)
        self.cols=[{} for rule in rules]
        self.rows=[];self.transitions=[];self.checks=0;self.compiled_columns=0;self.compiled_terms=0
    def __call__(self,mask):
        selected=self.fixed|(mask<<self.b)
        basis=Basis()
        for i,v in enumerate(self.rows):basis.add(v&selected,1<<i)
        while True:
            c,tag=basis.separate(self.delta&selected)
            if c is None:
                cert=[self.transitions[i] for i in bits(tag)]
                r=self.delta
                for i in bits(tag):r^=self.rows[i]
                assert not r&selected
                assert verify_no_separator(tuple(self.ms[i] for i in bits(selected)),self.rules,self.s,self.t,cert)
                return dict(ok=False,cut=r>>self.b,transitions=cert)
            assert not c&~selected
            for j,col in enumerate(self.cols):
                self.checks+=1
                p=ZERO
                for i in bits(c):
                    if i not in col:
                        col[i]=compile_rule(self.rules[j],(self.ms[i],))[0]
                        self.compiled_columns+=1;self.compiled_terms+=len(col[i])
                    p^=col[i]
                if p:
                    x=min(p,key=lambda m:(m.bit_count(),m));rule=self.rules[j];y=rule.apply(x)
                    assert rule.enabled(x)
                    v=lift(self.ms,x)^lift(self.ms,y)
                    assert dot(v,c) and basis.add(v&selected,1<<len(self.rows))
                    self.rows.append(v);self.transitions.append((j,x,y));break
            else:
                poly=frozenset(self.ms[i] for i in bits(c))
                assert verify_separator(self.rules,self.s,self.t,poly)
                return dict(ok=True,polynomial=sorted(poly))

class DirectionOracle:
    """Explicit-state abstraction: arbitrary Boolean predicates on selected features."""
    def __init__(self,values,edges,s,t,b,p):
        self.values,self.edges,self.s,self.t,self.b,self.p=tuple(values),tuple(edges),s,t,b,p
        self.fixed=(1<<b)-1
        self.edge_set=set(edges)
        self.checks=0
    def __call__(self,mask):
        selected=self.fixed|(mask<<self.b)
        v=[x&selected for x in self.values]
        adj={}
        for x,y in self.edges:
            self.checks+=1
            adj.setdefault(v[x],{}).setdefault(v[y],(x,y))
        start,end=v[self.s],v[self.t]
        parents={start:None};q=deque([start])
        while q and end not in parents:
            u=q.popleft()
            for w,edge in adj.get(u,{}).items():
                if w not in parents:parents[w]=(u,edge);q.append(w)
        if end not in parents:
            reach=sorted(parents)
            assert self.verify_predicate(mask,reach)
            return dict(ok=True,reachable_signatures=reach)
        path=[];u=end
        while parents[u] is not None:
            u,edge=parents[u];path.append(edge)
        path.reverse()
        cut=self.path_cut(mask,path)
        return dict(ok=False,cut=cut,path=path)
    def path_cut(self,mask,path):
        selected=self.fixed|(mask<<self.b)
        prev=self.s;diff=0
        for x,y in path:
            assert (x,y) in self.edge_set
            diff|=self.values[prev]^self.values[x];prev=y
        diff|=self.values[prev]^self.values[self.t]
        assert not diff&selected
        return diff>>self.b
    def verify_predicate(self,mask,reach):
        selected=self.fixed|(mask<<self.b);reach=set(reach)
        pred=[(x&selected) in reach for x in self.values]
        return pred[self.s] and not pred[self.t] and all(not pred[x] or pred[y] for x,y in self.edges)

class SymbolicDirectionOracle:
    """Learn abstract reachable signatures using exact Boolean polynomial checks.
    No explicit state graph. May be expensive for large selected vocabularies.
    """
    def __init__(self,rules,s,t,base,pool):
        self.rules,self.s,self.t=rules,s,t;self.base,self.pool=tuple(base),tuple(pool)
        self.ms=self.base+self.pool;self.b=len(base);self.fixed=(1<<self.b)-1
        self.checks=0;self.counterexamples=0;self.peak_terms=0;self.term_checks=0
    @staticmethod
    def predicate(indices,reach,polys):
        out=ZERO
        for u in reach:
            term=ONE
            for i,p in zip(indices,polys):term=mul(term,p if u&(1<<i) else p^ONE)
            out^=term
        return out
    def prepare(self,selected):
        indices=tuple(bits(selected));original=tuple(frozenset({self.ms[i]}) for i in indices)
        updated=[]
        for rule in self.rules:
            cols=[]
            for i in indices:
                p=ONE
                for j in bits(self.ms[i]):p=mul(p,rule.outputs[j])
                cols.append(p)
            updated.append(tuple(cols))
        return indices,original,updated
    def check(self,prepared,reach):
        indices,original,updated=prepared
        I=self.predicate(indices,reach,original)
        for j,(rule,cols) in enumerate(zip(self.rules,updated)):
            J=self.predicate(indices,reach,cols)
            residual=mul(rule.guard,mul(I,J^ONE))
            self.checks+=1;self.term_checks+=len(I)+len(J)+len(residual)
            self.peak_terms=max(self.peak_terms,len(I),len(J),len(residual))
            if residual:
                x=min(residual,key=lambda m:(m.bit_count(),m));y=rule.apply(x)
                assert rule.enabled(x) and ev(I,x) and not ev(I,y)
                return j,x,y
        return None
    def __call__(self,mask):
        selected=self.fixed|(mask<<self.b)
        sig=lambda x:lift(self.ms,x)&selected
        start,end=sig(self.s),sig(self.t);parents={start:None};prepared=self.prepare(selected)
        while end not in parents:
            witness=self.check(prepared,parents)
            if witness is None:
                return dict(ok=True,reachable_signatures=sorted(parents))
            j,x,y=witness;a,b=sig(x),sig(y)
            assert a in parents and b not in parents
            parents[b]=(a,(j,x,y));self.counterexamples+=1
        path=[];u=end
        while parents[u] is not None:
            u,edge=parents[u];path.append(edge)
        path.reverse();prev=self.s;diff=0
        for j,x,y in path:
            assert self.rules[j].enabled(x) and self.rules[j].apply(x)==y
            diff|=lift(self.ms,prev)^lift(self.ms,x);prev=y
        diff|=lift(self.ms,prev)^lift(self.ms,self.t)
        assert not diff&selected
        return dict(ok=False,cut=diff>>self.b,path=path)
    def verify_predicate(self,mask,reach):
        selected=self.fixed|(mask<<self.b);sig=lambda x:lift(self.ms,x)&selected
        return sig(self.s) in reach and sig(self.t) not in reach and self.check(self.prepare(selected),reach) is None

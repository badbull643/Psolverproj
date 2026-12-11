"""Typed reachability dispatcher. No natural-language translation or arbitrary code execution.
Every decisive verdict must pass a certificate verifier; unsupported goals abstain.
"""
from dataclasses import dataclass
from collections import deque
from time import perf_counter_ns
from conservation_base import Rule, identity, ONE, ZERO, mul, lift, verify_separator, compiled_basis, features, bits
from composition import Adaptive
from refine import SymbolicDirectionOracle
from directed import Directed, ResidueLibrary, verify as verify_directed, verify_residue, add
from lattice import Lattice, verify as verify_lattice, buffered_certificate

@dataclass(frozen=True)
class Boolean:
    n:int; rules:tuple; s:int; t:int
@dataclass(frozen=True)
class Integer:
    A:tuple; s:tuple; t:tuple; reversible:bool=False; guarded:bool=False

YES={'counts','buffered','explicit','signed_counts','signed_buffered','bool_path'}
NO={'integer','modular','potential','hole','guard_cut','deadlock','residue_cut','conservation','inductive','bool_cut'}

def validate(p):
    if isinstance(p,Boolean):
        assert type(p.n) is int and p.n>0 and type(p.s) is int and type(p.t) is int and 0<=p.s<1<<p.n and 0<=p.t<1<<p.n
        assert isinstance(p.rules,tuple) and all(isinstance(r,Rule) and len(r.outputs)==p.n for r in p.rules)
        assert all(type(m) is int and 0<=m<1<<p.n for r in p.rules for q in (r.guard,*r.outputs) for m in q)
    elif isinstance(p,Integer):
        assert p.A and p.A[0] and len(p.s)==len(p.t)==len(p.A) and all(len(row)==len(p.A[0]) for row in p.A)
        assert all(type(v) is int for row in p.A for v in row) and all(type(v) is int for v in p.s+p.t)
        assert not p.guarded or min(p.s+p.t)>=0
    else: raise ValueError('unsupported type')

def verify(p,c):
    try:
        validate(p); k=c['kind']
        if isinstance(p,Integer):
            if p.reversible:
                if c.get('expanded') is True:
                    A=tuple(row+tuple(-v for v in row) for row in p.A)
                    return verify_directed(A,p.s,p.t,c,p.guarded)
                if k in ('integer','modular'): return verify_lattice(p.A,p.s,p.t,c)
                if k not in ('signed_counts','signed_buffered') or (p.guarded and k!='signed_buffered'):return False
                return verify_lattice(p.A,p.s,p.t,dict(kind='path',counts=c['counts'])) and (k!='signed_buffered' or buffered_certificate(p.A,p.s,p.t,c['counts']))
            if k=='residue_cut':return len(p.A)==1 and min(p.A[0])>0 and verify_residue(list(p.A[0]),p.t[0]-p.s[0],c)
            # Positive 1D counts are legal from nonnegative source as all moves are positive.
            if k=='counts' and p.guarded and len(p.A)==1 and min(p.A[0])>0:return verify_directed(p.A,p.s,p.t,c,False)
            return verify_directed(p.A,p.s,p.t,c,p.guarded)
        if k=='conservation':
            ms=c['poly'];return all(type(m) is int and 0<=m<1<<p.n for m in ms) and len(set(ms))==len(ms) and verify_separator(p.rules,p.s,p.t,frozenset(ms))
        if k=='inductive':
            ms=c['features'];reach=c['reach'];mask=(1<<len(ms))-1
            if len(set(ms))!=len(ms) or not all(type(m) is int and 0<m<1<<p.n for m in ms):return False
            if not all(type(x) is int and 0<=x<=mask for x in reach):return False
            return SymbolicDirectionOracle(p.rules,p.s,p.t,(),tuple(ms)).verify_predicate(mask,set(reach))
        if k=='bool_path':
            x=p.s
            for j in c['moves']:
                if type(j) is not int or not 0<=j<len(p.rules) or not p.rules[j].enabled(x):return False
                x=p.rules[j].apply(x)
            return x==p.t
        if k=='bool_cut':
            S=set(c['states']);return p.s in S and p.t not in S and all(type(x) is int and 0<=x<1<<p.n for x in S) and all(r.apply(x) in S for x in S for r in p.rules if r.enabled(x))
        return False
    except (KeyError,TypeError,ValueError,AssertionError,IndexError,AttributeError):return False

def bool_bfs(p,cap):
    parents={p.s:None};Q=deque([p.s])
    while Q and p.t not in parents:
        x=Q.popleft()
        for j,r in enumerate(p.rules):
            if not r.enabled(x):continue
            y=r.apply(x)
            if y not in parents:
                if len(parents)>=cap:return dict(kind='unknown',reason='concrete state cap')
                parents[y]=(x,j);Q.append(y)
    if p.t not in parents:return dict(kind='bool_cut',states=sorted(parents))
    seq=[];x=p.t
    while parents[x] is not None:x,j=parents[x];seq.append(j)
    return dict(kind='bool_path',moves=seq[::-1])

def integer_bfs(p,cap):
    # Complete only if the queue exhausts. Positive 1D moves allow a sound target cap.
    A=p.A;cols=list(zip(*A));positive=len(A)==1 and min(A[0])>0
    parents={p.s:None};Q=deque([p.s]);goal=p.t
    if positive and p.t[0]<p.s[0]:return dict(kind='potential',row=[1])
    while Q and goal not in parents:
        x=Q.popleft()
        for j,a in enumerate(cols):
            y=add(x,a)
            if p.guarded and min(y)<0:continue
            if positive and y[0]>goal[0]:continue
            if y not in parents:
                if len(parents)>=cap:return dict(kind='unknown',reason='concrete state cap')
                parents[y]=(x,j);Q.append(y)
    if goal in parents:
        seq=[];x=goal
        while parents[x] is not None:x,j=parents[x];seq.append(j)
        return dict(kind='explicit',moves=seq[::-1])
    if p.guarded or positive:
        if positive and not p.guarded:
            return dict(kind='hole',row=[1],U=[[1]],moduli=[0],states=[[[x[0]-p.s[0]],x[0]-p.s[0]] for x in parents])
        return dict(kind='guard_cut',row=[1] if positive else [0]*len(A),states=[list(x) for x in parents])
    return dict(kind='hole',row=[0]*len(A),U=[[int(i==j) for j in range(len(A))] for i in range(len(A))],moduli=[0]*len(A),states=[[list(a-b for a,b in zip(x,p.s)),0] for x in parents])

class Dispatcher:
    def __init__(self,cap=10000,cache=True,mode='adaptive'):
        self.cap=cap;self.cache=cache;self.mode=mode;self.library={}
    def get(self,key,make):
        if self.cache:
            if key not in self.library:self.library[key]=make()
            return self.library[key]
        return make()
    def solve(self,p):
        start=perf_counter_ns();trace=[];c=dict(kind='unknown',reason='unsupported goal or state type')
        if isinstance(p,(Integer,Boolean)):
            validate(p)
            if isinstance(p,Integer):c=self.integer(p,trace)
            else:c=self.boolean(p,trace)
        search=perf_counter_ns()-start;start=perf_counter_ns();k=c['kind'];ok=verify(p,c) if k!='unknown' else False
        if k!='unknown' and not ok:raise AssertionError(('certificate rejected',k))
        return dict(status='REACHABLE' if ok and k in YES else 'UNREACHABLE' if ok and k in NO else 'UNKNOWN',certificate=c,trace=trace,search_ns=search,verify_ns=perf_counter_ns()-start)
    def integer(self,p,trace):
        if self.mode=='bfs':
            if p.reversible:
                A=tuple(row+tuple(-v for v in row) for row in p.A);c=integer_bfs(Integer(A,p.s,p.t,False,p.guarded),self.cap)
                return dict(c,expanded=True) if c['kind']!='unknown' else c
            return integer_bfs(p,self.cap)
        if p.reversible:
            trace.append('signed lattice');L=self.get(('L',p.A),lambda:Lattice(p.A));c=L.query(p.s,p.t)
            if c['kind']!='path':return c
            if not p.guarded:return dict(kind='signed_counts',counts=c['counts'])
            if buffered_certificate(p.A,p.s,p.t,c['counts']):return dict(kind='signed_buffered',counts=c['counts'])
            trace.append('directed guarded fallback with explicit inverse moves')
            A=tuple(row+tuple(-v for v in row) for row in p.A)
            D=self.get(('directed',A),lambda:Directed(A));c=D.query(p.s,p.t,True,self.cap)
            if c['kind']=='unknown':c=integer_bfs(Integer(A,p.s,p.t,False,True),self.cap)
            return dict(c,expanded=True) if c['kind']!='unknown' else c
        if len(p.A)==1 and min(p.A[0])>0 and min(p.A[0])<=self.cap and self.mode!='direct':
            trace.append('residue library');L=self.get(('residue',p.A),lambda:ResidueLibrary(list(p.A[0])));return L.query(p.t[0]-p.s[0])
        trace.append('directed lattice/cone/graded search');D=self.get(('directed',p.A),lambda:Directed(p.A));c=D.query(p.s,p.t,p.guarded,self.cap)
        if c['kind']=='unknown' and p.guarded:
            trace.append('bounded concrete fallback');c=integer_bfs(p,self.cap)
        return c
    def boolean(self,p,trace):
        if p.s==p.t:return dict(kind='bool_path',moves=[])
        if self.mode=='bfs':return bool_bfs(p,self.cap)
        ms=features(p.n,1);base=tuple(frozenset({m}) for m in ms)
        if self.mode=='adaptive' and p.n<=8:
            trace.append('obstruction-guided composition');a=Adaptive(p.rules,base);r=a.query(p.s,p.t,base,max_features=len(base)+4)
            if r['status']=='PROVED':return dict(kind='conservation',poly=r['poly'])
            trace.append(r['status'])
        else:
            trace.append('direct linear conservation');b=self.get(('linear',p.n,p.rules),lambda:compiled_basis(p.n,1,p.rules));z,_=b.separate(lift(ms,p.s)^lift(ms,p.t))
            if z is not None:return dict(kind='conservation',poly=[ms[i] for i in bits(z)])
        # Small vocabulary directional refinement; stop rather than explode 2^q.
        if self.mode=='adaptive' and p.n<=12:
            trace.append('directional abstraction');O=SymbolicDirectionOracle(p.rules,p.s,p.t,(),ms);mask=0
            for _ in range(4):
                v=O(mask)
                if v['ok']:
                    indices=list(bits(mask));reach=[sum(((x>>i)&1)<<j for j,i in enumerate(indices)) for x in v['reachable_signatures']]
                    return dict(kind='inductive',features=[ms[i] for i in indices],reach=reach)
                if not v['cut']:break
                mask|=v['cut']&-v['cut']
        trace.append('exact concrete fallback');return bool_bfs(p,self.cap)

def encode_binary(s):return sum((c=='1')<<i for i,c in enumerate(s))
def bitwise(s,t):
    assert len(s)==len(t) and set(s+t)<=set('01');n=len(s);rules=[]
    for i in range(n):
        for j in range(n):
            if i==j:continue
            a,b=1<<i,1<<j;out=list(identity(n));out[i]=frozenset({a,b,a|b});out[j]=frozenset({a,b});rules.append(Rule(tuple(out)))
    return Boolean(n,tuple(rules),encode_binary(s),encode_binary(t))
def encode_pieces(s):return sum((1<<(2*i+(c=='R'))) for i,c in enumerate(s) if c!='_')
def pieces(s,t):
    assert len(s)==len(t) and set(s+t)<=set('LR_');n=2*len(s);rules=[]
    for i in range(len(s)):
        for typ,d in ((0,-1),(1,1)):
            j=i+d
            if not 0<=j<len(s):continue
            a=1<<(2*i+typ);b=1<<(2*j);c=b<<1;guard=mul(frozenset({a}),mul(frozenset({0,b}),frozenset({0,c})))
            out=list(identity(n));out[2*i+typ]=ZERO;out[2*j+typ]=ONE
            rules.append(Rule(tuple(out),guard))
    return Boolean(n,tuple(rules),encode_pieces(s),encode_pieces(t))

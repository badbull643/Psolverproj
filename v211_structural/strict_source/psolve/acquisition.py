"""V128 vector holes + V197 B proposal generalization + V178 names.

Empty initial catalogue. Only completed explicit proofs can become examples.
Templates are UNTRUSTED proof-program proposals; every invocation is replayed
through the original elementary checker. No host mathematical implementation.
"""
import hashlib,json
from fractions import Fraction
from . import base_objects as O,proof_rules as Q
from .program_kernel import Invalid

def canonical(v):return json.dumps(v,sort_keys=True,separators=(',',':'))
def name(wire):return 'B-cut-'+hashlib.sha256(canonical(wire).encode()).hexdigest()[:20]
def ismeta(x):return x.op=='learn/hole' and len(x.args)==2
def classify(x):
    if x.kind=='atom' and type(x.atom) in (int,Fraction):return 'number'
    if x.kind=='atom' and type(x.atom)is bool:return 'boolean'
    return None
def accepts(x,sort):return classify(x)==sort

# V128 shared vector-key allocator, preserving repeated occurrences.
class Generalizer:
    def __init__(self,a,m):self.a=a;self.m=m;self.tables={}
    def _id(self,table,key,values):
        if key not in table:
            if len(table)>=8:raise Invalid('generalization hole limit')
            table[key]=(len(table),values)
        return table[key][0]
    def meta(self,sort,xs):
        table=self.tables.setdefault(sort,{})
        idx=self._id(table,tuple(xs),tuple(xs))
        return self.a.call('learn/hole',self.a.symbol(sort),self.a.atom(idx))
    def go(self,xs):
        self.m.pay('cut_generalize');x=xs[0]
        if all(z is x for z in xs):return x
        s=classify(x)
        if s and all(classify(z)==s for z in xs):return self.meta(s,xs)
        if not all(z.kind==x.kind and type(z.atom)is type(x.atom) and z.atom==x.atom and len(z.children)==len(x.children) for z in xs):raise Invalid('incompatible rigid cut')
        if not x.children:return x
        return self.a.make(x.kind,tuple(self.go(tuple(z.children[i] for z in xs)) for i in range(len(x.children))),x.atom)

# V197 one-way typed structural matching and instantiation, with only the
# numeric/Boolean atom-hole sorts. No binder or operation hole is admitted.
def matches(p,x,bindings,m):
    b=dict(bindings)
    def go(u,v):
        m.pay('learn_match')
        if ismeta(u):
            sort=u.args[0].atom
            if not accepts(v,sort):return False
            if u in b:return b[u] is v
            b[u]=v;return True
        if u is v:return True
        return u.kind==v.kind and type(u.atom)is type(v.atom) and u.atom==v.atom and len(u.children)==len(v.children) and all(go(f,g) for f,g in zip(u.children,v.children))
    return b if go(p,x) else None

def instantiate(a,x,b):
    a.pay('learn_instantiate')
    if ismeta(x):
        if x not in b:raise Invalid('unresolved proof program binding')
        return b[x]
    if not x.children:return x
    return a.make(x.kind,tuple(instantiate(a,y,b) for y in x.children),x.atom)

def shape(x,m):
    m.pay('cut_shape')
    s=classify(x)
    if s:return ('hole',s)
    return (x.kind,type(x.atom).__name__,x.atom,tuple(shape(y,m) for y in x.children))

def holes(x,m):
    todo=[x];seen=set();out=set()
    while todo:
        q=todo.pop()
        if q in seen:continue
        seen.add(q);m.pay('learn_scan')
        if ismeta(q):out.add(q)
        else:todo.extend(q.children)
    return out

class Library:
    def __init__(self,a,m,cap):
        self.a,self.m,self.cap=a,m,cap;self.examples={};self.entries=[];self.names=set();self.index={}
    def proposals(self,g):
        for entry in self.index.get(g.op,()):
            self.m.pay('library_match_attempt')
            n,t,p0,p1=O.need(entry,'definition/acquired',4)
            # A full proof template, not a primitive or a new proof rule.
            pat=O.need(t,'proof/step',4)[0]
            b=matches(pat,g,{},self.m)
            if b is None:continue
            try:proof=instantiate(self.a,t,b)
            except Invalid:continue
            yield n.atom,proof
    def observe(self,p):
        a=self.a;m=self.m
        if len(self.entries)>=self.cap:return None
        goal,rule,payload,children=O.need(p,'proof/step',4)
        # Mine only complete LOCAL leaf/single-inference fragments. This is
        # the V197 connected-cut prior, with explicit proof boundary intact.
        # Complete small proofs are bounded by structural proof size.
        stack=[p];nn=0
        while stack:
            q=stack.pop();m.pay('learn_scan');nn+=1
            if nn>6:return None
            stack.extend(O.need(q,'proof/step',4)[3].args)
        key=shape(p,m);old=self.examples.get(key)
        if old is None:
            if len(self.examples)<self.cap*4:self.examples[key]=p
            return None
        if old is p:return None
        try:
            gen=Generalizer(a,m);template=gen.go((old,p));pat=O.need(template,'proof/step',4)[0]
            hs=holes(template,m)
            if not hs or not hs<=holes(pat,m):return None
            # Both concrete source examples must bind and reproduce exactly.
            for original in (old,p):
                b=matches(pat,O.need(original,'proof/step',4)[0],{},m)
                if b is None or instantiate(a,template,b) is not original:return None
            n=name(a.pack(template))
            if n in self.names:return None
            entry=a.call('definition/acquired',a.symbol(n),template,old,p)
            self.entries.append(entry);self.names.add(n);self.index.setdefault(pat.op,[]).append(entry)
            return entry
        except Invalid:return None
    def snapshot(self):
        a=self.a
        return a.call('library/state',a.seq(*self.entries),a.seq(*(a.seq(a.datum(k),p) for k,p in self.examples.items())))
    @classmethod
    def restore(cls,a,m,cap,wire):
        obj=cls(a,m,cap);entries,examples=O.need(wire,'library/state',2)
        # Checkpoint reconstruction does not execute new proof proposals.
        for row in examples.args:
            k,p=row.args;obj.examples[a.value(k)]=p
        for entry in entries.args:
            n,t,p0,p1=O.need(entry,'definition/acquired',4)
            pat=O.need(t,'proof/step',4)[0]
            if n.atom in obj.names:raise Invalid('duplicate acquired name')
            obj.entries.append(entry);obj.names.add(n.atom);obj.index.setdefault(pat.op,[]).append(entry)
        if len(obj.entries)>cap:raise Invalid('foreign library size')
        return obj

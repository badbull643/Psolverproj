"""V197: recurrence-mined conditional B proof programs.

V131 connected cuts, V128 vector-keyed holes, V132 validation subset
selection. A learned program is an UNTRUSTED proof proposal. It has no
new semantic proof rule; the original Checker validates every invocation.
"""
import hashlib,json,itertools,collections
from . import base_objects as O,base_engine as B,contracts as H,agenda_curriculum as AC
Invalid=B.Invalid

def canonical(v):return json.dumps(v,sort_keys=True,separators=(',',':'))
def name(wire):return 'B-cut-'+hashlib.sha256(canonical(wire).encode()).hexdigest()[:20]
def isproof(x):return x.op=='proof' and len(x.args)==2
def ismeta(x):return x.op=='learn/hole' and len(x.args)==2
def taskhole(x):return x.op=='task/evaluate'
def termhole(x):return x.op is not None and x.op.startswith('term/')
def children(w,m):
    def go(x):
        m.pay('cut_walk')
        if isproof(x):yield x
        else:
            for y in x.children:yield from go(y)
    yield from go(w.args[1])
def proofs(w,m):
    seen=set();todo=[w]
    while todo:
        p=todo.pop()
        if p in seen:continue
        seen.add(p);yield p;todo.extend(children(p,m))
def cuts(w,m):
    """Connected root/one-child prefix cuts anywhere in a checked DAG.
    Complete proof boundary is explicit, including every outside reference."""
    for p in proofs(w,m):
        yield p,frozenset([p])
        for q in children(p,m):yield p,frozenset([p,q])

def classify(x):
    if taskhole(x):return 'evaluation'
    if termhole(x):return 'term'
    if x.kind=='atom' and type(x.atom)is int:return 'integer'
    return None

def shape(x,inside,m):
    m.pay('cut_shape')
    if isproof(x) and x not in inside:return ('boundary',shape(x.args[0],inside,m))
    if x.op=='contract':return ('contract',x) # ordinary interned invariant data
    s=classify(x)
    if s:return ('hole',s)
    return (x.kind,type(x.atom).__name__,x.atom,tuple(shape(y,inside,m) for y in x.children))

def visible_contracts(x,inside,m):
    m.pay('cut_scan')
    if isproof(x) and x not in inside:return
    if x.op=='contract':yield x;return
    if classify(x):return
    for y in x.children:yield from visible_contracts(y,inside,m)

class Generalizer(H.Generalizer):
    """Actual V128 shared vector-hole allocator, adapted to B sorts.
    Whole terms/evaluation tasks opaque to avoid binder capture; cut body
    holes only bind existing exact proof boundaries. No value literals used."""
    def __init__(self,a,m,inside):
        super().__init__();self.a=a;self.m=m;self.inside=inside;self.tables=collections.defaultdict(dict);self.boundaries=[]
    def meta(self,sort,xs):
        idx=self._id(self.tables[sort],tuple(xs),tuple(xs))
        return self.a.call('learn/hole',self.a.symbol(sort),self.a.atom(idx))
    def go(self,xs):
        a=self.a;self.m.pay('cut_generalize')
        x=xs[0]
        if all(isproof(z) and z not in inside for z,inside in zip(xs,self.inside)):
            t=self.go(tuple(z.args[0] for z in xs))
            q=a.call('proof',t,self.meta('proof-body',tuple(z.args[1] for z in xs)))
            if q not in self.boundaries:self.boundaries.append(q)
            return q
        if x.op=='contract':
            if not all(z is x for z in xs):raise Invalid('nonrecurring contract')
            return x
        s=classify(x)
        if s and all(classify(z)==s for z in xs):return self.meta(s,xs)
        if not all(z.kind==x.kind and type(z.atom)is type(x.atom) and z.atom==x.atom and len(z.children)==len(x.children) for z in xs):raise Invalid('incompatible rigid cut')
        if not x.children:return x
        return a.make(x.kind,tuple(self.go(tuple(z.children[i] for z in xs)) for i in range(len(x.children))),x.atom)
    def scheme(self,roots):
        p=self.go(tuple(roots))
        if not self.boundaries:raise Invalid('no explicit premise boundary')
        return self.a.call('learned-scheme',p,self.a.seq(*self.boundaries))

def accepts(x,sort):
    if sort=='proof-body':return x.op is not None and x.op.startswith('proof/')
    return classify(x)==sort

def matches(p,x,bindings,m):
    """One-way type-preserving match against concrete interned data.
    No learned metavariable may appear in an actual input."""
    b=dict(bindings)
    def go(u,v):
        m.pay('learn_match')
        if ismeta(u):
            sort=u.args[0].atom
            if not accepts(v,sort):return False
            if u in b:return b[u] is v
            # A concrete B graph may not carry proposal metas into a binding.
            # Check DAG once, not exponential syntax recursion.
            seen=set();todo=[v]
            while todo:
                z=todo.pop()
                if z in seen:continue
                seen.add(z);m.pay('learn_occurs')
                if ismeta(z):return False
                todo.extend(z.children)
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

def boundary(w,inside,m):
    out=[];seen=set()
    def go(p):
        if p in seen:return
        seen.add(p)
        if p not in inside:out.append(p);return
        for q in children(p,m):go(q)
    go(w);return tuple(out)

def apply(a,s,t,facts,m):
    root,ps=O.need(s,'learned-scheme',2)
    if not isproof(root) or ps.kind!='tuple' or len(ps.args)!=len(facts):return
    b=matches(root.args[0],t,{},m)
    if b is None:return
    # V130 partial bindings shared across all premises; V131 complete cut
    # boundary, no omitted assumptions. Small cutoff is supplied.
    for ordered in itertools.permutations(facts):
        v=b
        for p,q in zip(ps.args,ordered):
            v=matches(p,q,v,m)
            if v is None:break
        if v is not None:
            try:w=instantiate(a,root,v)
            except Invalid:continue
            if w.args[0] is t:yield w

def contracts(s,m):
    seen=set();todo=[s.args[0]]
    while todo:
        x=todo.pop()
        if x in seen:continue
        seen.add(x);m.pay('learn_scan')
        if x.op=='contract':yield x;continue
        if ismeta(x):continue
        todo.extend(x.children)

def select_portfolio(candidates,validation_hits):
    """Reuse actual V132 subset enumerator, rank exact validation matches.
    No theorem claim from sampled replay; empty portfolio is meaningful.
    Cost ranking policy itself remains supplied."""
    rows=[]
    for ix in AC.subsets(candidates,min(4,len(candidates))):
        hit=set().union(*(validation_hits[j] for j in ix))
        rank=(-len(hit),len(ix),sum(len(candidates[j]['scheme']['nodes']) for j in ix),ix)
        rows.append((rank,ix,sorted(hit)))
    rows.sort();rank,ix,hit=rows[0]
    return [candidates[i] for i in ix],dict(trials=len(rows),covered=len(hit),selected=list(ix),hits=hit,rows=[dict(indices=list(i),hits=h) for _,i,h in rows])

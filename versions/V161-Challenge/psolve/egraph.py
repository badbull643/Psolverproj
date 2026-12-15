"""V122: proof-carrying typed e-classes and multi-cost extraction.

Saturation is a search heuristic, not a kernel rule. Every class union has
an equality explanation using V121's exact equations and congruence steps.
Canonical e-nodes share child classes; concrete witness aliases are retained
for explanations. The final extracted proof never depends on the union-find.
"""
from dataclasses import dataclass,asdict
from collections import defaultdict,deque
from itertools import product
from functools import lru_cache
import json,math,copy
from . import terms as T,reasoning as R,lemmas as L,equivalence as E,obligations as O,spaces as S

canonical=L.canonical
OPS={'add':1,'sub':1,'mul':4,'neg':1}
OBJECTIVES={'size':0,'work':1,'information':2}

@dataclass(frozen=True)
class Limits:
    rounds:int=6
    nodes:int=192
    matches:int=24000
    proof_steps:int=2048
    frontier:int=24
    extraction_rounds:int=48
    extraction_candidates:int=20000
    def __post_init__(self):
        if any(type(v) is not int or v<1 for v in asdict(self).values()):raise ValueError('invalid e-graph limits')
    def to_data(self):return asdict(self)
    @classmethod
    def from_data(cls,d):
        result=cls(**d)
        if result.to_data()!=d:raise ValueError('inconsistent limits')
        return result

@dataclass(frozen=True,eq=False)
class Node:
    term:T.Node
    children:tuple

@dataclass(frozen=True,eq=False)
class Choice:
    node:int
    children:tuple
    term:T.Node
    size:int
    work:int
    deps:frozenset
    key:str
    def row(self):return (self.size,self.work,len(self.deps),tuple(sorted(self.deps)),self.key)

def dominates(a,b):
    return a.deps<=b.deps and a.size<=b.size and a.work<=b.work and (a.deps!=b.deps or a.size!=b.size or a.work!=b.work or a.key<=b.key)

def slice_program(context,steps,result):
    n=len(context.assumptions);todo=[result];needed=set()
    while todo:
        i=todo.pop()
        if i<n or i in needed:continue
        needed.add(i);todo.extend(steps[i-n].premises)
    mapping={i:i for i in range(n)};out=[]
    for i in sorted(needed):
        st=steps[i-n];mapping[i]=n+len(out)
        out.append(O.Step(st.operation,mapping[st.source] if st.source is not None else None,st.arguments,tuple(mapping[j] for j in st.premises)))
    return O.Program(context,tuple(out),mapping[result])

class Graph:
    def __init__(self,context,seeds,schemes=(),mode='explore',limits=Limits()):
        context.validate();E.Library(schemes)
        if mode not in ('simplify','explore'):raise ValueError('unknown rewrite mode')
        self.context=context;self.declared=context.numeric_symbols;self.schemes=schemes;self.mode=mode;self.limits=limits
        self.facts=list(context.assumptions);self.steps=[];self.eq_cache={}
        self.nodes=[];self.parent=[];self.ids={};self.edges=[];self.adj=defaultdict(list)
        self.match_checks=0;self.applied=set();self.rounds=0;self.status='initial';self.reason=''
        self.extract_status='not_run';self.extract_checks=0;self.extract_rounds=0;self.fronts={};self.extract_limited=False
        self.seed_ids=tuple(self.intern(t) for t in seeds)
        # Only established and typed numeric equality facts can merge classes.
        for i,t in enumerate(context.assumptions):
            if t.op!='eq':continue
            try:E.eqpoly(t);E.sort_links(self.declared,self.facts,(t,))
            except ValueError:continue
            a,b=map(self.intern,t.args);self.merge(a,b,i,'assumption')
        self.rebuild()
    def fork(self):
        """Branch-local mutable containers; immutable terms/steps are shared."""
        g=copy.copy(self)
        for name in ('facts','steps','nodes','parent','edges'):
            setattr(g,name,list(getattr(self,name)))
        for name in ('eq_cache','ids'):
            setattr(g,name,dict(getattr(self,name)))
        g.adj=defaultdict(list,{k:list(v) for k,v in self.adj.items()})
        g.applied=set(self.applied);g.fronts={}
        g.extract_status='not_run';g.extract_checks=0;g.extract_rounds=0;g.extract_limited=False
        return g
    def find(self,i):
        while self.parent[i]!=i:
            self.parent[i]=self.parent[self.parent[i]];i=self.parent[i]
        return i
    def intern(self,t):
        L.poly(t);E.sort_links(self.declared,self.facts,(t,))
        k=O.key(t)
        if k in self.ids:return self.ids[k]
        children=tuple(self.intern(a) for a in t.args if isinstance(a,T.Node))
        if len(self.nodes)>=self.limits.nodes:raise S.SearchIncomplete('e-graph concrete node budget')
        i=len(self.nodes);self.nodes.append(Node(t,children));self.parent.append(i);self.ids[k]=i
        return i
    def signature(self,i):
        n=self.nodes[i];t=n.term
        return (t.op,tuple(self.find(j) for j in n.children)) if n.children else ('leaf',O.key(t))
    def classes(self):
        # Match one concrete witness per canonical e-node, not all aliases.
        classes=defaultdict(dict)
        for i in range(len(self.nodes)):
            root=self.find(i);sig=self.signature(i)
            old=classes[root].get(sig)
            if old is None or (E.cost(self.nodes[i].term),O.key(self.nodes[i].term))<(E.cost(self.nodes[old].term),O.key(self.nodes[old].term)):
                classes[root][sig]=i
        return {r:tuple(sorted(ns.values())) for r,ns in classes.items()}
    def representative(self,root):
        return min((i for i in range(len(self.nodes)) if self.find(i)==self.find(root)),key=lambda i:(E.cost(self.nodes[i].term),O.key(self.nodes[i].term)))
    def add_step(self,t,step):
        if len(self.steps)>=self.limits.proof_steps:raise S.SearchIncomplete('e-graph proof-step budget')
        # New steps are verified on construction by the old kernel.
        checked=O.checked_step(self.context,self.facts,step)
        if not R.same(t,checked):raise ValueError('e-graph proof constructor disagrees with checker')
        i=len(self.facts);self.facts.append(t);self.steps.append(step);return i
    def add_kernel_step(self,step):
        # Import an existing primitive certificate: check once, then append.
        if len(self.steps)>=self.limits.proof_steps:raise S.SearchIncomplete('e-graph proof-step budget')
        fact=O.checked_step(self.context,self.facts,step)
        i=len(self.facts);self.facts.append(fact);self.steps.append(step);return i
    def equation(self,a,b,refs=(),multipliers=()):
        eq=a==b;k=O.key(eq)
        if k in self.eq_cache:return self.eq_cache[k]
        actual,st=E.make_equation(self.declared,self.facts,eq,refs,E.Certificate(tuple(T.wrap(x) for x in multipliers)))
        i=self.add_step(actual,st);self.eq_cache[k]=i;return i
    def rewrite(self,source,path,eq_index,a,b):
        out,st=E.make_rewrite(self.declared,self.facts,source,path,a==b,(eq_index,),explicit=True)
        k=O.key(out)
        if out.op=='eq' and k in self.eq_cache:return self.eq_cache[k]
        i=self.add_step(out,st)
        if out.op=='eq':self.eq_cache[k]=i
        return i
    def oriented(self,i,a,b):
        t=self.facts[i]
        if R.same(t,a==b):return i
        if R.same(t,b==a):return self.equation(a,b,(i,),(-1,))
        raise ValueError('wrong equality edge')
    def merge(self,a,b,proof,reason):
        if not (R.same(self.facts[proof],self.nodes[a].term==self.nodes[b].term) or R.same(self.facts[proof],self.nodes[b].term==self.nodes[a].term)):raise ValueError('uncertified class merge')
        ra,rb=self.find(a),self.find(b)
        if ra==rb:return False
        self.parent[max(ra,rb)]=min(ra,rb)
        self.edges.append((a,b,proof,reason));self.adj[a].append((b,proof));self.adj[b].append((a,proof))
        return True
    def explain(self,a,b):
        ta,tb=self.nodes[a].term,self.nodes[b].term
        if self.find(a)!=self.find(b):raise ValueError('expressions are not proven equivalent')
        if R.same(ta,tb):return self.equation(ta,tb)
        k=O.key(ta==tb)
        if k in self.eq_cache:return self.eq_cache[k]
        todo=deque([a]);prev={a:None}
        while todo and b not in prev:
            i=todo.popleft()
            for j,p in self.adj[i]:
                if j not in prev:prev[j]=(i,p);todo.append(j)
        if b not in prev:raise ValueError('class without explanation path')
        path=[];j=b
        while j!=a:
            i,p=prev[j];path.append((i,j,p));j=i
        result=None
        for i,j,p in reversed(path):
            oriented=self.oriented(p,self.nodes[i].term,self.nodes[j].term)
            result=oriented if result is None else self.equation(ta,self.nodes[j].term,(result,oriented),(1,1))
        self.eq_cache[k]=result
        return result
    def congruence(self,a,b):
        x,y=self.nodes[a],self.nodes[b]
        if self.signature(a)!=self.signature(b):raise ValueError('wrong congruence pair')
        result=self.equation(x.term,x.term)
        for i,(u,v) in enumerate(zip(x.children,y.children)):
            if u==v:continue
            p=self.explain(u,v);result=self.rewrite(result,(1,i),p,self.nodes[u].term,self.nodes[v].term)
        if not R.same(self.facts[result],x.term==y.term):raise ValueError('congruence reconstruction mismatch')
        return result
    def rebuild(self):
        # A child union can create a new parent congruence; iterate to closure.
        while True:
            table={};changed=False
            for i in range(len(self.nodes)):
                sig=self.signature(i);j=table.setdefault(sig,i)
                if self.find(i)!=self.find(j):
                    p=self.congruence(i,j);self.merge(i,j,p,'congruence');changed=True
            if not changed:return
    def match(self,pattern,root,bindings,classes):
        self.match_checks+=1
        if self.match_checks>self.limits.matches:raise S.SearchIncomplete('e-graph class-match budget')
        root=self.find(root)
        if pattern.op=='hole':
            h=pattern.args[0]
            if h in bindings:
                if self.find(bindings[h])==root:yield bindings
            else:yield bindings|{h:root}
            return
        for i in classes.get(root,()):
            n=self.nodes[i]
            if n.term.op!=pattern.op:continue
            if not n.children:
                if R.same(n.term,pattern):yield bindings
                continue
            if len(pattern.args)!=len(n.children):continue
            def descend(k,b):
                if k==len(n.children):yield b;return
                for x in self.match(pattern.args[k],n.children[k],b,classes):yield from descend(k+1,x)
            yield from descend(0,bindings)
    def bindings(self,scheme,direction,classes):
        left=scheme.equation.args[direction]
        def conditions(i,b):
            if i==len(scheme.premises):yield b;return
            p=scheme.premises[i]
            for root in sorted(classes):
                for x in self.match(p.args[0],root,b,classes):
                    for y in self.match(p.args[1],root,x,classes):yield from conditions(i+1,y)
        for root in sorted(classes):
            for b in self.match(left,root,{},classes):
                for x in conditions(0,b):yield root,x
    def apply(self,scheme,direction,root,b):
        # Choose concrete class representatives for holes. Reconstitute the
        # matched pattern and prove its congruence to the matched e-class.
        values={h:self.nodes[self.representative(r)].term for h,r in b.items()}
        token=(scheme.name,direction,tuple(sorted((h,O.key(t)) for h,t in values.items())))
        if token in self.applied:return
        self.applied.add(token)
        before=L.replace(scheme.equation.args[direction],values)
        ps=tuple(L.replace(p,values) for p in scheme.premises)
        try:
            eq,cert=scheme.instantiate(before,ps,direction)
            for t in (before,eq.args[1],*(a for p in ps for a in p.args)):L.poly(t)
        except (ValueError,KeyError):return # outside admitted polynomial fragment
        a,b_=map(self.intern,eq.args);pairs=tuple(tuple(map(self.intern,p.args)) for p in ps)
        self.rebuild()
        if self.find(a)!=self.find(root):raise ValueError('class match failed congruence reconstruction')
        if any(self.find(x)!=self.find(y) for x,y in pairs):raise ValueError('conditional class match not established')
        if self.find(a)==self.find(b_):return
        refs=tuple(self.explain(x,y) for x,y in pairs)
        t,st=E.make_equation(self.declared,self.facts,eq,refs,cert);p=self.add_step(t,st)
        self.merge(a,b_,p,scheme.name);self.rebuild()
    def saturate(self):
        try:
            for r in range(self.limits.rounds):
                self.rounds=r+1;start=(len(self.nodes),len(self.edges))
                # Snapshot matches before mutating the class partition.
                classes=self.classes();proposals=[];seen=set()
                for scheme in self.schemes:
                    for d in scheme.directions(self.mode):
                        for root,b in self.bindings(scheme,d,classes):
                            tag=(scheme.name,d,root,tuple(sorted(b.items())))
                            if tag not in seen:seen.add(tag);proposals.append((scheme,d,root,b))
                for scheme,d,root,b in proposals:self.apply(scheme,d,root,b)
                if (len(self.nodes),len(self.edges))==start:
                    self.status='saturated';return self
            self.status='round_limit';self.reason='saturation round limit'
        except S.SearchIncomplete as e:
            self.status='budget_exhausted';self.reason=str(e)
        return self
    def _choice(self,i,children):
        n=self.nodes[i]
        t=T.Node(n.term.op,*(c.term for c in children)) if n.children else n.term
        size=1+sum(c.size for c in children);work=OPS.get(t.op,0)+sum(c.work for c in children)
        deps=frozenset().union(*(c.deps for c in children)) if children else frozenset(L.symbols((t,)))
        if size>256:self.extract_limited=True;return None
        try:L.poly(t)
        except ValueError:self.extract_limited=True;return None
        return Choice(i,children,t,size,work,deps,O.key(t))
    def extract(self):
        """Pareto relaxation over canonical e-nodes, including cyclic classes.

        Subset-information, node-count and weighted arithmetic cost dominate
        componentwise. A positive node cost prevents zero-cost cycle witnesses.
        """
        classes=self.classes();fronts={r:[] for r in classes};checks=0
        for iteration in range(self.limits.extraction_rounds):
            self.extract_rounds=iteration+1;changed=False
            for root,nodes in sorted(classes.items()):
                for i in nodes:
                    n=self.nodes[i];child_fronts=[tuple(fronts[self.find(j)]) for j in n.children]
                    if any(not f for f in child_fronts):continue
                    for parts in product(*child_fronts):
                        checks+=1
                        if checks>self.limits.extraction_candidates:
                            self.extract_status='candidate_budget';self.extract_checks=checks;self.fronts=fronts;return fronts
                        c=self._choice(i,parts)
                        if c is None or any(dominates(x,c) for x in fronts[root]):continue
                        row=[x for x in fronts[root] if not dominates(c,x)]+[c]
                        row.sort(key=lambda ch:ch.row())
                        if len(row)>self.limits.frontier:
                            self.extract_limited=True;row=row[:self.limits.frontier]
                        old=[x.row() for x in fronts[root]]
                        if [x.row() for x in row]!=old:fronts[root]=row;changed=True
            if not changed:
                self.extract_status='limited_frontier' if self.extract_limited else 'fixed_point';break
        else:self.extract_status='extraction_round_limit'
        self.extract_checks=checks;self.fronts=fronts;return fronts
    def candidates(self,seed,available=None):
        if not self.fronts:self.extract()
        row=self.fronts.get(self.find(seed),[])
        return tuple(c for c in row if available is None or c.deps<=set(available))
    def prove_choice(self,start,c,cache=None):
        if cache is None:cache={}
        key=(start,c.key)
        if key in cache:return cache[key]
        if self.find(start)!=self.find(c.node):raise ValueError('choice not in requested class')
        result=self.explain(start,c.node)
        for j,(child,choice) in enumerate(zip(self.nodes[c.node].children,c.children)):
            a=self.nodes[child].term;b=choice.term
            if R.same(a,b):continue
            proof=self.prove_choice(child,choice,cache)
            result=self.rewrite(result,(1,j),proof,a,b)
        if not R.same(self.facts[result],self.nodes[start].term==c.term):raise ValueError('wrong extracted representation')
        cache[key]=result;return result
    def program(self,result):
        p=slice_program(self.context,self.steps,result)
        if not R.same(p.run(),self.facts[result]):raise ValueError('e-graph explanation failed independent replay')
        return p
    def stats(self):
        return dict(concrete_nodes=len(self.nodes),canonical_enodes=len({self.signature(i) for i in range(len(self.nodes))}),classes=len(self.classes()),unions=len(self.edges),congruence_unions=sum(e[3]=='congruence' for e in self.edges),proof_steps_generated=len(self.steps),rounds=self.rounds,match_checks=self.match_checks,extraction_rounds=self.extract_rounds,extraction_candidates=self.extract_checks)
    def snapshot(self):
        return dict(context=self.context.to_data(),steps=[s.to_data() for s in self.steps],
                    nodes=[dict(id=i,term=R.encode(n.term),children=list(n.children)) for i,n in enumerate(self.nodes)],
                    classes=[dict(id=r,enodes=list(nodes),members=[i for i in range(len(self.nodes)) if self.find(i)==r]) for r,nodes in sorted(self.classes().items())],
                    unions=[dict(left=a,right=b,proof=p,reason=reason) for a,b,p,reason in self.edges])


def verify_snapshot(data):
    """Replay shared proof DAG and re-establish every asserted class membership.

    No saturation, matching, union-find state, learner or extraction used.
    This checks soundness of the exported partition, not saturation completeness.
    """
    context=O.context_from_data(data['context'])
    facts=O.replay(context,tuple(O.Step.from_data(s) for s in data['steps']))
    nodes=data['nodes'];terms=[];parent=list(range(len(nodes)))
    def find(i):
        if type(i) is not int or not 0<=i<len(parent):raise ValueError('invalid class reference')
        while parent[i]!=i:i=parent[i]
        return i
    for i,n in enumerate(nodes):
        t=R.decode(n['term']);L.poly(t);E.sort_links(context.numeric_symbols,facts,(t,))
        if n['id']!=i or type(n['children']) is not list or any(type(j) is not int or not 0<=j<i for j in n['children']):raise ValueError('invalid node identity or children')
        children=tuple(a for a in t.args if isinstance(a,T.Node))
        if len(children)!=len(n['children']) or any(not R.same(a,terms[j]) for a,j in zip(children,n['children'])):raise ValueError('node/child mismatch')
        terms.append(t)
    if len({O.key(t) for t in terms})!=len(terms):raise ValueError('duplicate concrete node')
    for e in data['unions']:
        a,b,p=e['left'],e['right'],e['proof'];ra,rb=find(a),find(b)
        if type(p) is not int or not 0<=p<len(facts) or ra==rb:raise ValueError('invalid union witness')
        if not (R.same(facts[p],terms[a]==terms[b]) or R.same(facts[p],terms[b]==terms[a])):raise ValueError('union equality not established')
        # Every term has already been checked for exact numeric typing.
        parent[max(ra,rb)]=min(ra,rb)
    expected=defaultdict(list)
    for i in range(len(nodes)):expected[find(i)].append(i)
    actual={r['id']:r['members'] for r in data['classes']}
    if len(actual)!=len(data['classes']) or actual!=dict(expected):raise ValueError('forged partition')
    def sig(i):
        return (terms[i].op,tuple(find(j) for j in nodes[i]['children'])) if nodes[i]['children'] else ('leaf',O.key(terms[i]))
    for r in data['classes']:
        members=r['members'];enodes=r['enodes']
        if any(i not in members for i in enodes) or len({sig(i) for i in enodes})!=len(enodes) or {sig(i) for i in enodes}!={sig(i) for i in members}:
            raise ValueError('invalid canonical e-node list')
    return dict(nodes=len(nodes),classes=len(expected),unions=len(data['unions']),proof_steps=len(data['steps']))


def _pack(context,seed,schemes,mode,limits,available):
    return dict(context=context.to_data(),seed=R.encode(seed),library=E.Library(schemes).to_data(),mode=mode,limits=limits.to_data(),available=R.encode(available))

class FormSpace(S.Space):
    kind='proof-carrying equivalent forms'
    finite=True
    def __init__(self,data):
        context=O.context_from_data(data['context']);seed=R.decode(data['seed']);schemes=E.Library.from_data(data['library']).schemes
        self.graph=Graph(context,(seed,),schemes,data['mode'],Limits.from_data(data['limits'])).saturate()
        self.seed=self.graph.seed_ids[0];self.graph.extract()
        self.choices=self.graph.candidates(self.seed,R.decode(data['available']))
        self.rows=tuple(c.row() for c in self.choices)
    def __iter__(self):return iter(self.rows)
    def size(self):return len(self.rows)

def form_space(data):return FormSpace(json.loads(data))

def optimize(seed,context,schemes=(),objective='size',mode='explore',limits=Limits(),available=None):
    """Select an actually represented Pareto candidate with ordinary term queries."""
    from .evaluate import witness_term
    if objective not in OBJECTIVES:raise ValueError('unknown representation objective')
    if available is not None:available=tuple(sorted(set(available)))
    domain=T.Node('dom_equivalent_forms',T.wrap(canonical(_pack(context,seed,schemes,mode,limits,available))))
    x=T.var('_form');score=x[OBJECTIVES[objective]];q=T.minimum(x,domain,score)
    report=dict(original=R.encode(seed),objective=objective,minimum_query=R.encode(q))
    try:best=T.fast(q)({})
    except S.SearchIncomplete as e:return dict(report,status='budget_exhausted',reason=str(e))
    except ValueError as e:return dict(report,status='unsupported',reason=str(e))
    if best is None:
        space=form_space(canonical(_pack(context,seed,schemes,mode,limits,available)));g=space.graph
        status='frontier_unresolved' if g.status!='saturated' or g.extract_status!='fixed_point' else 'no_representation_in_frontier'
        return dict(report,status=status,graph_status=g.status,extraction_status=g.extract_status,stats=g.stats())
    witness=T.exists(x,domain,score==best);space=None
    def configure(s):
        nonlocal space
        space=s
    answer=witness_term(witness,{},configure)
    if not answer['value']:raise ValueError('frontier cost witness missing')
    g=space.graph;c=next(c for c in space.choices if c.row()==answer['witness'])
    try:p=g.program(g.prove_choice(space.seed,c))
    except S.SearchIncomplete as e:return dict(report,status='explanation_budget',reason=str(e),graph_status=g.status,stats=g.stats())
    except ValueError as e:return dict(report,status='representation_proof_unresolved',reason=str(e),graph_status=g.status,stats=g.stats())
    if not R.same(p.run(),seed==c.term):raise ValueError('extracted equality mismatch')
    return dict(report,status='proved_representation',graph_status=g.status,graph_reason=g.reason,extraction_status=g.extract_status,score=best,
                form=R.encode(c.term),costs=dict(size=c.size,work=c.work,information=len(c.deps)),dependencies=R.encode(tuple(sorted(c.deps))),
                witness_query=R.encode(witness),frontier=R.encode(space.rows),program=p.to_data(),stats=g.stats(),graph=g.snapshot())

@lru_cache(maxsize=128)
def normal_program(context_data,source,library_data):
    """Goal-independent shared normalization of one established comparison.

    The returned local program references only facts in this particular state.
    It is expanded into pre-existing V121 kernel steps by the outer synthesizer.
    """
    context=O.context_from_data(json.loads(context_data));t=context.assumptions[source]
    try:
        E.comparison(t)
        g=Graph(context,t.args,E.Library.from_data(json.loads(library_data)).schemes,'simplify',Limits(rounds=4,nodes=96,matches=8000,proof_steps=1024,frontier=12,extraction_rounds=24,extraction_candidates=8000)).saturate()
        g.extract();result=source
        for j,start in enumerate(g.seed_ids):
            row=g.candidates(start)
            if not row:continue
            c=min(row,key=lambda x:x.row());old=g.nodes[start].term
            if R.same(old,c.term):continue
            i=g.prove_choice(start,c);result=g.rewrite(result,(j,),i,old,c.term)
        if result==source:
            if g.status=='budget_exhausted' or g.extract_status!='fixed_point':raise S.SearchIncomplete('shared representation frontier incomplete')
            return None
        p=g.program(result)
        return canonical(p.to_data())
    except ValueError:return None

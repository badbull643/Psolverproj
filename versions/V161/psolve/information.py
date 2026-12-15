"""V123: state-local, typed comparison classes and proof-carrying applicability.

Relations are directional, tagged, and only established facts enter buckets.
Requests seed expression nodes; they are never assumed as propositions.
All transports and applications expand into existing V121 kernel steps.
"""
from collections import defaultdict
from functools import lru_cache
from dataclasses import dataclass
import json
from . import terms as T, reasoning as R, obligations as O, lemmas as L, equivalence as E, egraph as G, spaces as S

canonical=L.canonical
LIMITS=G.Limits(rounds=4,nodes=128,matches=16000,proof_steps=1536)

def typed(context,t):
    try:
        E.comparison(t);E.sort_links(context.numeric_symbols,context.assumptions,(t,))
        return True
    except ValueError:return False

@dataclass(frozen=True,eq=False)
class Action:
    kind:str
    rule:str
    program:O.Program
    operands:tuple
    conclusion:object=None
    def row(self,i):
        return (i,self.kind,self.rule,O.key(self.program.run() if self.conclusion is None else self.conclusion),len(self.program.steps),self.operands)
    def rank(self):
        return (len(self.program.steps),self.kind,self.rule,self.operands,canonical(self.program.to_data()))

class InformationIndex:
    def __init__(self,context,lemmas=(),rewrites=(),requests=(),mode='simplify',limits=LIMITS):
        context.validate();L.Library(lemmas);E.Library(rewrites)
        self.context=context;self.lemmas=lemmas;self.requests=tuple(t for t in requests if typed(context,t))
        self.indices=tuple(i for i,t in enumerate(context.assumptions) if typed(context,t))
        seeds=tuple(a for t in (*(context.assumptions[i] for i in self.indices),*self.requests) for a in t.args)
        self.graph=G.Graph(context,seeds,rewrites,mode,limits).saturate()
        if self.graph.status!='saturated':raise S.SearchIncomplete(self.graph.reason or self.graph.status)
        self.buckets=defaultdict(list);self.opaque=tuple(i for i in range(len(context.assumptions)) if i not in self.indices)
        self.refresh()
        self.transports={};self.exact_checks=0;self.proposals=0;self.raw_tuples=0;self.class_tuples=0;self.unsupported=0
    def refresh(self):
        self.buckets=defaultdict(list)
        for i in self.indices:self.buckets[self.key(self.context.assumptions[i])].append(i)
    def key(self,t,intern=False):
        g=self.graph
        ids=tuple(g.intern(a) if intern else g.ids[O.key(a)] for a in t.args)
        if intern:g.rebuild()
        return (t.op,*(g.find(i) for i in ids))
    def match(self,p,k,b,classes):
        if p.op!=k[0]:return
        for x in self.graph.match(p.args[0],k[1],b,classes):
            yield from self.graph.match(p.args[1],k[2],x,classes)
    def matches(self,patterns,classes,b=None):
        keys=tuple(sorted(self.buckets))
        def recurse(i,b,used):
            if i==len(patterns):yield b,used;return
            for k in keys:
                for x in self.match(patterns[i],k,b,classes):yield from recurse(i+1,x,used+(k,))
        yield from recurse(0,{} if b is None else b,())
    def exact_bindings(self,patterns,ks,bindings):
        # Preserve exact cheap syntax when aliases agree without transport.
        # This is a bounded structural join within the matched class buckets,
        # not a product of all concrete representations of all subexpressions.
        g=self.graph
        def recurse(i,b):
            if i==len(patterns):yield b;return
            key=(ks[i][0],*(g.find(r) for r in ks[i][1:]))
            for j in self.buckets.get(key,()):
                self.exact_checks+=1;g.match_checks+=1
                if g.match_checks>g.limits.matches:raise S.SearchIncomplete('information exact-witness join budget')
                x=dict(b)
                if L.match(patterns[i],self.context.assumptions[j],x) and all(
                    g.find(g.ids[O.key(t)])==g.find(bindings[h]) for h,t in x.items()):
                    yield from recurse(i+1,x)
        yield from recurse(0,{})
    def values(self,b):
        g=self.graph
        return {h:g.nodes[g.representative(r)].term for h,r in b.items()}
    def transport(self,source,target):
        """Transport exactly one established relation along certified equalities."""
        g=self.graph;t=g.facts[source];token=(source,O.key(target))
        if token in self.transports:return self.transports[token]
        k=self.key(target,True);self.refresh()
        if self.key(t,True)!=k: # intern can merge class roots; recompute
            if self.key(t)!=self.key(target):raise ValueError('relation transport across unproved classes')
        result=source
        for j,(a,b) in enumerate(zip(t.args,target.args)):
            if R.same(a,b):continue
            proof=g.explain(g.ids[O.key(a)],g.ids[O.key(b)])
            result=g.rewrite(result,(j,),proof,a,b)
        if not R.same(g.facts[result],target):raise ValueError('wrong transported comparison')
        self.transports[token]=result
        return result
    def proof_program(self,j):return self.graph.program(j)
    def fact_ref(self,i):return i
    def witness(self,target):
        k=self.key(target,True);self.refresh();sources=self.buckets.get(k,())
        # Exact premises cost zero. Otherwise compare actual sliced proof lengths.
        for i in sources:
            if R.same(self.context.assumptions[i],target):return i,self.fact_ref(i)
        options=[]
        for i in sources:
            j=self.transport(self.fact_ref(i),target);options.append((len(self.proof_program(j).steps),i,j))
        if not options:return None
        _,i,j=min(options);return i,j
    def actions(self,all_alternatives=False,include_established=False):
        g=self.graph;classes=g.classes();proposals=[];seen=set()
        # Match the snapshot before adding concrete representatives to the graph.
        for l in self.lemmas:
            raw=quot=1
            for p in l.premises:
                raw*=sum(len(v) for k,v in self.buckets.items() if k[0]==p.op)
                quot*=sum(k[0]==p.op for k in self.buckets)
            self.raw_tuples+=raw;self.class_tuples+=quot
            for b,ks in self.matches(l.premises,classes):
                tag=(l.name,tuple(sorted(b.items())),ks)
                if tag not in seen:seen.add(tag);proposals.append((l,b,ks))
        self.proposals=len(proposals)
        candidates=defaultdict(dict);established={O.key(t) for t in self.context.assumptions}
        def offer(kind,rule,j,sources):
            k=O.key(g.facts[j])
            if k in established and not include_established:return
            a=Action(kind,rule,self.proof_program(j),sources,g.facts[j])
            candidates[k][a.rank()]=a
        # Normal form action preserves the earlier representation-to-bound bridge.
        for k,srcs in tuple(sorted(self.buckets.items())):
            if k[0]=='eq':continue # reflexive normalization adds no information
            target=T.Node(k[0],*(g.nodes[g.representative(r)].term for r in k[1:]))
            if O.key(target) in established:continue
            pair=self.witness(target)
            if pair is not None:offer('normalize','',pair[1],(pair[0],))
        for l,b,ks in proposals:
            # Canonical bindings enable noncanonical matches; exact bindings
            # retain cheaper existing syntax when possible. Compare checked
            # slice costs instead of forcing an expensive canonical operand.
            variants=[self.values(b),*self.exact_bindings(l.premises,ks,b)]
            used=set()
            for values in variants:
                token=tuple(sorted((h,O.key(t)) for h,t in values.items()))
                if token in used:continue
                used.add(token)
                ps=tuple(L.replace(p,values) for p in l.premises)
                try:conclusion,cert=l.instantiate(ps)
                except ValueError:self.unsupported+=1;continue
                if O.key(conclusion) in established and not include_established:continue
                pairs=tuple(self.witness(p) for p in ps)
                if any(p is None for p in pairs):raise ValueError('class match lacks established premise')
                refs=tuple(p[1] for p in pairs)
                links=E.sort_links(self.context.numeric_symbols,g.facts,(*ps,conclusion,*cert.multipliers))
                st=O.Step('algebra_typed',refs[0],(conclusion,canonical(cert.to_data()),len(refs)),refs+links)
                j=g.add_step(conclusion,st);sources=tuple(p[0] for p in pairs)
                offer('lemma',l.name,j,sources)
                # A requested equivalent conclusion can be returned in this
                # action. Only proven equality/congruence, never target truth.
                for t in self.requests:
                    if t.op!=conclusion.op or (O.key(t) in established and not include_established) or R.same(t,conclusion):continue
                    self.key(conclusion,True);self.refresh()
                    if self.key(t)==self.key(conclusion):
                        offer('lemma_request',l.name,self.transport(j,t),sources)
        # Reify requested syntax only from a known comparison or a proved equality.
        for t in self.requests:
            if O.key(t) in established:continue
            pair=self.witness(t)
            if pair is not None:offer('request','',pair[1],(pair[0],))
            elif t.op=='eq':
                a,b=(g.ids[O.key(x)] for x in t.args)
                if g.find(a)==g.find(b):offer('equality','',g.explain(a,b),())
        return tuple(a for k in sorted(candidates) for a in (tuple(candidates[k][r] for r in sorted(candidates[k])) if all_alternatives else (candidates[k][min(candidates[k])],)))
    def requirements(self,target):
        """Missing concrete premises of a conclusion-matched route, not necessity."""
        if not typed(self.context,target):return []
        g=self.graph;k=self.key(target,True);self.refresh();classes=g.classes();rows=[];seen=set()
        for l in self.lemmas:
            for b in self.match(l.conclusion,k,{},classes):
                # Extend bindings with known fact classes when possible, keeping
                # incomplete bindings too so that missing inputs remain visible.
                bindings=[b]
                for p in l.premises:
                    extended=[]
                    for x in bindings:
                        if L.hole_ids(p)<=set(x):extended.append(x);continue
                        found=[y for key in sorted(self.buckets) for y in self.match(p,key,x,classes)]
                        extended.extend(found or [x])
                    bindings=extended
                for x in bindings:
                    values=self.values(x);token=(l.name,tuple(sorted((h,O.key(t)) for h,t in values.items())))
                    if token in seen:continue
                    seen.add(token);premises=[]
                    # A fully bound route must instantiate a valid theorem and
                    # have a reconstructible conclusion in the requested class.
                    if all(L.hole_ids(p)<=set(values) for p in l.premises):
                        try:
                            out,_=l.instantiate(tuple(L.replace(p,values) for p in l.premises))
                        except ValueError:
                            self.unsupported+=1;continue
                        self.key(out,True);self.refresh()
                        if self.key(out)!=self.key(target):raise ValueError('conclusion class reconstruction failed')
                    for p in l.premises:
                        if not L.hole_ids(p)<=set(values):
                            premises.append(dict(status='unbound',pattern=R.encode(p)));continue
                        t=L.replace(p,values);pair=self.witness(t)
                        premises.append(dict(status='missing' if pair is None else 'established',premise=R.encode(t),
                                             program=None if pair is None else g.program(pair[1]).to_data()))
                    rows.append(dict(rule=l.name,bindings=R.encode(tuple(sorted(values.items()))),premises=premises))
        return rows
    def stats(self):
        self.refresh()
        return dict(self.graph.stats(),typed_facts=len(self.indices),fact_classes=len(self.buckets),opaque_facts=len(self.opaque),
                    raw_operand_tuples=self.raw_tuples,class_operand_tuples=self.class_tuples,matched_proposals=self.proposals,exact_witness_checks=self.exact_checks,unsupported_instances=self.unsupported)
    def snapshot(self):
        self.refresh()
        return dict(graph=self.graph.snapshot(),classes=[dict(key=list(k),facts=v) for k,v in sorted(self.buckets.items())],opaque=list(self.opaque))

def verify_snapshot(data):
    """Independently reconstruct the comparison partition from checked unions."""
    summary=G.verify_snapshot(data['graph']);graph=data['graph'];context=O.context_from_data(graph['context'])
    roots={i:r['id'] for r in graph['classes'] for i in r['members']}
    keys={O.key(R.decode(n['term'])):roots[n['id']] for n in graph['nodes']}
    expected=defaultdict(list);opaque=[]
    for i,t in enumerate(context.assumptions):
        if typed(context,t):expected[(t.op,*(keys[O.key(a)] for a in t.args))].append(i)
        else:opaque.append(i)
    if data['classes']!=[dict(key=list(k),facts=v) for k,v in sorted(expected.items())] or data['opaque']!=opaque:
        raise ValueError('forged comparison partition')
    return dict(summary,typed_facts=sum(map(len,expected.values())),fact_classes=len(expected),opaque_facts=len(opaque))

def pack(context,lemmas,rewrites,requests,mode,limits=LIMITS):
    return dict(context=context.to_data(),lemmas=L.Library(lemmas).to_data(),rewrites=E.Library(rewrites).to_data(),
                requests=R.encode(requests),mode=mode,limits=limits.to_data())

@lru_cache(maxsize=32)
def decoded_lemmas(data):return L.Library.from_data(json.loads(data)).lemmas
@lru_cache(maxsize=32)
def decoded_rewrites(data):return E.Library.from_data(json.loads(data)).schemes

def index(data):
    d=json.loads(data)
    return InformationIndex(O.context_from_data(d['context']),decoded_lemmas(canonical(d['lemmas'])),
        decoded_rewrites(canonical(d['rewrites'])),R.decode(d['requests']),d['mode'],G.Limits.from_data(d['limits']))

@lru_cache(maxsize=128)
def catalog(data):
    i=index(data);actions=i.actions(all_alternatives=True)
    return tuple((a.row(j),canonical(a.program.to_data())) for j,a in enumerate(actions))

class ActionSpace(S.Space):
    kind='proof-carrying information actions'
    finite=True
    def __init__(self,data):self.rows=tuple(r for r,_ in catalog(data))
    def __iter__(self):return iter(self.rows)
    def size(self):return len(self.rows)

def action_space(data):return ActionSpace(data)

def action_domain(context,lemmas=(),rewrites=(),requests=(),mode='simplify',limits=LIMITS):
    return T.Node('dom_information_actions',T.wrap(canonical(pack(context,lemmas,rewrites,requests,mode,limits))))

def action_query(context,lemmas=(),rewrites=(),requests=(),mode='simplify',limits=LIMITS):
    x=T.var('_action');return T.setof(x,action_domain(context,lemmas,rewrites,requests,mode,limits),T.wrap(True))

def minimum_query(context,target,lemmas=(),rewrites=(),mode='simplify',limits=LIMITS):
    x=T.var('_action');d=action_domain(context,lemmas,rewrites,(target,),mode,limits)
    return T.minimum(x,T.setof(x,d,x[3]==O.key(target)),x[4])

class RequirementSpace(S.Space):
    kind='conditional information routes'
    finite=True
    def __init__(self,data):
        d=json.loads(data);i=index(canonical(d['index']));target=R.decode(d['target'])
        self.routes=i.requirements(target)
        self.rows=tuple((j,r['rule'],sum(p['status']=='missing' for p in r['premises']),
                         sum(p['status']=='unbound' for p in r['premises']),
                         tuple((p['status'],canonical(p.get('premise',p.get('pattern')))) for p in r['premises']))
                        for j,r in enumerate(self.routes))
    def __iter__(self):return iter(self.rows)
    def size(self):return len(self.rows)

def requirement_space(data):return RequirementSpace(data)

def requirement_domain(context,target,lemmas=(),rewrites=(),mode='simplify',limits=LIMITS):
    data=dict(index=pack(context,lemmas,rewrites,(target,),mode,limits),target=R.encode(target))
    return T.Node('dom_information_requirements',T.wrap(canonical(data)))

def requirement_query(context,target,lemmas=(),rewrites=(),mode='simplify',limits=LIMITS):
    x=T.var('_route');return T.setof(x,requirement_domain(context,target,lemmas,rewrites,mode,limits),T.wrap(True))

def minimum_missing_query(context,target,lemmas=(),rewrites=(),mode='simplify',limits=LIMITS):
    x=T.var('_route');d=requirement_domain(context,target,lemmas,rewrites,mode,limits)
    return T.minimum(x,T.setof(x,d,x[3]==0),x[2])

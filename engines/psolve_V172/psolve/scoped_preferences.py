"""V166. Empirical applicability of typed preference operations.

The boundary adapter knows the inherited dispatch semantics. Inside the
policy an action has an opaque identity, quantitative predictions and a
nominal operation role. Roles are compared by equality, never by magnitude.
A relation is supported by distinct measured decision checkpoints, not by
the presence of a numeric score. This is empirical coverage, not statistical
confidence, causal sufficiency, or a proof of an action's future utility.
"""
from copy import deepcopy
from collections import defaultdict
from itertools import combinations
from . import typed_preferences as N, preference_learning as L, outcome_learning as O
from . import terms as T, reasoning as R, task_population as Q, evidence_allocation as E

KINDS=('joint_evidence','conflict','source_probe')
ROLES={'joint_evidence':('upper_search','lower_search','acquire_cover'),
       'conflict':('continue_direct','acquire_cover'),
       'source_probe':('defer','probe_restriction')}
MIN_STATES=2

def role(kind,i):
    # Interpret *dispatch meanings* only at the original worker boundary.
    if type(i) is not int:raise ValueError('dispatch token')
    if kind=='joint_evidence':
        if i==-1:return 'upper_search'
        if i==-2:return 'lower_search'
        if i>=0:return 'acquire_cover'
    if kind=='conflict':
        if i==-1:return 'continue_direct'
        if i>=0:return 'acquire_cover'
    if kind=='source_probe':
        if i==-2:return 'defer'
        if i>=0:return 'probe_restriction'
    raise ValueError('unknown dispatch meaning')

def offers(rows,context):
    kind=context['kind']
    return tuple((*r,role(kind,r[0])) for r in L.validated_rows(rows,4,(2,)))

def pair_role(a,b):return tuple(sorted((a,b)))

def scoped_labels(data):
    """Validate role annotations against the supplied original dispatcher."""
    out=defaultdict(list)
    for d in data:
        O.validate_labels([d]);k=d['kind']
        if k not in KINDS or not isinstance(d['signature'],str) or not d['signature']:raise ValueError('bad context')
        if d['winner_role']!=role(k,d['winner'][0]) or d['loser_role']!=role(k,d['loser'][0]):raise ValueError('foreign operation role')
        out[k].append(d)
    return out

def annotate(d,k):
    return dict(d,kind=k,winner_role=role(k,d['winner'][0]),loser_role=role(k,d['loser'][0]))

def support(data):
    states=defaultdict(set)
    for d in data:states[pair_role(d['winner_role'],d['loser_role'])].add(d['signature'])
    return tuple((p,tuple(sorted(s))) for p,s in sorted(states.items()))

def make_name(entries):
    entries=tuple(entries)
    if tuple(k for k,_,_ in entries)!=KINDS:raise ValueError('noncanonical scopes')
    for k,keys,st in entries:
        if keys is not None:N.make_name(keys)
        if tuple(sorted(st))!=st or len({p for p,_ in st})!=len(st):raise ValueError('noncanonical support')
        for p,ss in st:
            if len(p)!=2 or p!=pair_role(*p) or any(r not in ROLES[k] for r in p) or not ss or tuple(sorted(set(ss)))!=ss:raise ValueError('invalid evidence scope')
        if (keys is None)!= (not st):raise ValueError('missing policy/support')
    body=('scoped_preferences_v1',MIN_STATES,entries)
    return dict(name='scoped_preference_'+Q.digest(body),definition=R.encode(body))

def read_name(name):
    body=R.decode(name['definition'])
    if body[:2]!=('scoped_preferences_v1',MIN_STATES) or len(body)!=3 or make_name(body[2])!=name:raise ValueError('foreign scoped definition')
    return {k:(keys,st) for k,keys,st in body[2]}

def learn(runtime,data):
    grouped=scoped_labels(data);entries=[];reports={}
    for k in KINDS:
        labels=grouped[k];a=N.learn(runtime,labels);st=support(labels)
        keys=N.read_name(a['name']) if a['name'] else None
        reports[k]=dict(acquisition=a,support=[dict(roles=list(p),states=list(ss),eligible=len(ss)>=MIN_STATES) for p,ss in st],
                        strict_pairs=len(labels),distinct_states=len({d['signature'] for d in labels}))
        entries.append((k,keys,st))
    return dict(name=make_name(entries),scopes=reports)

def evaluate(runtime,name,kind,rows,guard=True):
    """Actual T non-dominated set. Every permitted edge is a strict
    comparison of the SAME context-local typed key. No global extrapolation
    and no cyclic preference graph. Dispatch is separate.
    Rows already carry role names, so arbitrary recoding of IDs with roles
    carried along cannot change the set of semantic survivors.
    """
    keys,st=read_name(name)[kind]
    rows=tuple(tuple(r) for r in rows)
    L.validated_rows([r[:4] for r in rows],4,(2,))
    if any(len(r)!=5 or r[4] not in ROLES[kind] for r in rows):raise ValueError('invalid typed offer')
    allowed=frozenset(q for p,ss in st if len(ss)>=MIN_STATES for q in (p,p[::-1]))
    if not guard and keys is not None:allowed=frozenset((a,b) for a in ROLES[kind] for b in ROLES[kind])
    if keys is None:allowed=frozenset()
    x,y=T.var('_offer'),T.var('_other');r=T.param('_offers');p=T.param('_supported')
    if keys is None:
        q=T.setof(x,r,True)
    else:
        k=lambda v:T.wrap(tuple(L.expression(e,v) for e in keys))
        q=T.setof(x,r,T.forall(y,r,~(T.member(T.wrap((y[4],x[4])),p)&(k(y)<k(x)))))
    tid,res=runtime.term(q,{'_offers':rows,'_supported':allowed})
    survivors=frozenset(a[0] for a in res)
    def beats(a,b):return (a[4],b[4]) in allowed and N.key(keys,a)<N.key(keys,b)
    expected=frozenset(b[0] for b in rows if not any(beats(a,b) for a in rows))
    if survivors!=expected or not survivors:raise ValueError('foreign scoped preference')
    unknown=[(a[0],b[0],a[4],b[4]) for a,b in combinations(rows,2) if (a[4],b[4]) not in allowed]
    # Ties of supported scalar comparisons remain ties.
    return tid,survivors,unknown

class Controller(E.Controller):
    def __init__(self,runtime,name,prior,*args,guard=True,**kw):
        read_name(name);L.read_name(prior);self.pref=deepcopy(name);self.prior=deepcopy(prior);self.guard=guard
        super().__init__(runtime,*args,**kw)
    def decide(self,rows,context):
        typed=offers(rows,context)
        task,best,unknown=evaluate(self.runtime,self.pref,context['kind'],typed,self.guard)
        fallback=None
        if len(best)>1:
            fallback,i=L.choose(self.runtime,self.prior,[r[:4] for r in typed if r[0] in best])
        else:i=next(iter(best))
        self.decisions.append(dict(task=task,context=context,rows=[list(r[:4]) for r in typed],
            typed_offers=[list(r) for r in typed],chosen=i,preferred=sorted(best),unsupported=[list(r) for r in unknown],
            fallback_task=fallback,policy=self.pref['name'],guard=self.guard,paid=self.paid(),remaining=self.remaining()))
        return i

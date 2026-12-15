"""V165: a nominally equivariant *set-valued* preference definition.

The offer interface supplies the roles. A compositional information check
rejects scalar use of nominal data, rather than choosing features by fit.
Dispatch of an integer token is separate from the semantic minimizer set.
"""
from copy import deepcopy
from . import preference_learning as L, outcome_learning as O
from . import terms as T, reasoning as R, evidence_allocation as E, task_population as Q

ROLES=('nominal','quantity','quantity','quantity')
POSITIVE=(2,)

def check(e,roles=ROLES):
    """Sound conservative syntactic invariant certificate, not a complete
    algebraic equivalence checker. Every accepted expression's numeric value
    is unchanged by every bijective renaming of the nominal column.
    """
    op,*args=e
    if op=='field':
        if len(args)!=1 or type(args[0]) is not int or not 0<=args[0]<len(roles):
            raise ValueError('unknown field')
        i=args[0]
        return dict(ok=roles[i]=='quantity',fields=[i],nominal=[] if roles[i]=='quantity' else [i])
    if op not in ('neg','add','sub','mul','div') or len(args)!=(1 if op=='neg' else 2):
        raise ValueError('unknown scalar operation')
    cs=[check(a,roles) for a in args]
    return dict(ok=all(c['ok'] for c in cs),fields=sorted({i for c in cs for i in c['fields']}),
                nominal=sorted({i for c in cs for i in c['nominal']}))

def grammar():
    return tuple(e for e in L.grammar(len(ROLES),POSITIVE) if check(e)['ok'])

def make_name(keys):
    keys=tuple(keys)
    if not 1<=len(keys)<=2 or len(set(keys))!=len(keys) or any(k not in grammar() for k in keys):
        raise ValueError('invalid typed preference')
    body=('nominal_argmin_v1',ROLES,POSITIVE,keys)
    return dict(name='typed_preference_'+Q.digest(body),definition=R.encode(body))

def read_name(name):
    body=R.decode(name['definition'])
    if len(body)!=4 or body[:3]!=('nominal_argmin_v1',ROLES,POSITIVE) or make_name(body[3])!=name:
        raise ValueError('foreign typed preference')
    return body[3]

def key(keys,row):
    return tuple(L.literal(e,row) for e in keys)

def literal_best(keys,rows):
    v=min(key(keys,r) for r in rows)
    return frozenset(r[0] for r in rows if key(keys,r)==v)

def choose(runtime,name,rows):
    keys=read_name(name);rows=L.validated_rows(rows,len(ROLES),POSITIVE)
    x,y=T.var('_offer'),T.var('_other');offers=T.param('_offers')
    # A semantic minimum is an entire equivalence class. No nominal order,
    # arithmetic, or identity-specific constant is an input to its predicate.
    k=lambda v:T.wrap(tuple(L.expression(e,v) for e in keys))
    q=T.setof(x,offers,T.forall(y,offers,~(k(y)<k(x))))
    task,best=runtime.term(q,{'_offers':rows})
    ids=frozenset(r[0] for r in best)
    if ids!=literal_best(keys,rows) or not ids:raise ValueError('foreign minimizer set')
    return task,ids

def loss(keys,pairs):
    """Worst-case pair loss on an unresolved tie; do not give the learner
    credit for choosing the favorable member via a nominal dispatch rule."""
    wrong=[p for p in pairs if key(keys,p[0])>=key(keys,p[1])]
    tied=sum(key(keys,a)==key(keys,b) for a,b,_,_ in pairs)
    return sum(p[2] for p in wrong),sum(p[3] for p in wrong),len(wrong),tied

def rank_query():
    c,p=T.var('_candidate'),T.var('_pair');pairs=T.param('_pairs');signs=T.param('_signs')
    s1=signs[c[0]][p[0]];s2=T.if_(c[1]>=0,signs[c[1]][p[0]],0)
    sign=T.if_(s1!=0,s1,s2);wrong=sign>=0
    return T.minimum(c,T.param('_candidates'),T.wrap((T.total(p,pairs,p[1],wrong),T.total(p,pairs,p[2],wrong),
        T.count(p,pairs,wrong),T.count(p,pairs,sign==0),c[2],c[0],c[1])))

def missing_information(pairs):
    """Exact obstruction for any strict, row-local semantic preference:
    equal semantic profiles cannot be strictly ordered. A cycle of obligations
    also rules out every single context-free strict ordering, not only this
    finite grammar. Return original measured pair indices as witnesses."""
    graph={};same=[]
    for j,(a,b,_,_) in enumerate(pairs):
        u,v=a[1:],b[1:]
        if u==v:same.append(j)
        else:graph.setdefault(u,[]).append((v,j))
    visiting=set();done=set();path=[];edges=[]
    def find(u):
        visiting.add(u);path.append(u)
        for v,j in graph.get(u,[]):
            if v in visiting:return edges[path.index(v):]+[j]
            if v not in done:
                edges.append(j);ret=find(v)
                if ret is not None:return ret
                edges.pop()
        visiting.remove(u);path.pop();done.add(u)
        return None
    cycle=None
    for u in graph:
        if u not in done:
            cycle=find(u)
            if cycle is not None:break
    return dict(indistinguishable_pairs=same,cycle=cycle)

def learn(runtime,data):
    pairs=O.validate_labels(data)
    all_exprs=tuple(L.grammar(len(ROLES),POSITIVE));exprs=grammar()
    audit=[dict(expression=R.encode(e),information=check(e)) for e in all_exprs]
    if not pairs:return dict(status='no_measured_preference',name=None,grammar_audit=audit)
    indexed=tuple((j,p[0],p[1]) for j,p in enumerate(pairs));signs=[];trace=[]
    for e in exprs:
        tid,sets=runtime.term(L.compare_query(e),{'_pairs':indexed})
        bad,good=(frozenset(p[0] for p in part) for part in sets)
        actual=tuple(1 if j in bad else -1 if j in good else 0 for j in range(len(pairs)))
        expected=tuple((L.literal(e,a)>L.literal(e,b))-(L.literal(e,a)<L.literal(e,b)) for a,b,_,_ in pairs)
        if actual!=expected or bad&good:raise ValueError('foreign comparison')
        signs.append(actual);trace.append(dict(task=tid,expression=R.encode(e),signs=list(actual)))
    candidates=tuple((i,j,L.complexity(e)+(0 if j<0 else L.complexity(exprs[j])))
                     for i,e in enumerate(exprs) for j in (-1,*range(len(exprs))) if j!=i)
    task,score=runtime.term(rank_query(),{'_pairs':tuple((j,g,c) for j,(_,_,g,c) in enumerate(pairs)),
        '_signs':tuple(signs),'_candidates':candidates})
    def keys(i,j):return (exprs[i],) if j<0 else (exprs[i],exprs[j])
    expected=min((*loss(keys(i,j),pairs),size,i,j) for i,j,size in candidates)
    if score!=expected:raise ValueError('foreign typed optimum')
    i,j=score[-2:];ks=keys(i,j);name=make_name(ks)
    return dict(status='finite_typed_optimum',name=name,pairs=len(pairs),components=len(exprs),
        rejected_components=len(all_exprs)-len(exprs),candidates=len(candidates),score=list(score),task=task,
        component_pair_evaluations=len(exprs)*len(pairs),policy_pair_evaluations=len(candidates)*len(pairs),
        grammar_audit=audit,component_evidence=trace,missing_information=missing_information(pairs),
        unsatisfied_pairs=[j for j,(a,b,_,_) in enumerate(pairs) if key(ks,a)>=key(ks,b)],
        tied_pairs=[j for j,(a,b,_,_) in enumerate(pairs) if key(ks,a)==key(ks,b)])

class Controller(E.Controller):
    def __init__(self,runtime,name,*args,**kw):
        read_name(name);self.preference_name=deepcopy(name)
        super().__init__(runtime,*args,**kw)
    def decide(self,rows,context):
        task,best=choose(self.runtime,self.preference_name,rows)
        # Compatibility only: existing integer-dispatch tie rule. This
        # single action is NOT promised equivariant on a non-singleton set.
        i=min(best)
        self.decisions.append(dict(task=task,context=context,rows=[list(x) for x in rows],chosen=i,
            preferred=sorted(best),tie=len(best)>1,policy=self.preference_name['name'],
            paid=self.paid(),remaining=self.remaining()))
        return i

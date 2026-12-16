"""V168: within-trajectory contrast and dimension-consistent action keys.

Same finite state grammar as V167. Each eligible split must cross at least
two individual measured problem trajectories. Validation is an empirical
gate, not a theorem about future outcomes. No new proof operation.
"""
from collections import defaultdict
from copy import deepcopy
from fractions import Fraction
from itertools import combinations
from . import typed_preferences as N, preference_learning as L, outcome_learning as O
from . import scoped_preferences as S, terms as T, task_population as Q, reasoning as R

SCHEMA=('size','lower','checked_upper','provisional_upper','paid','remaining','cap','offers')
UNITS=('cardinality',)*4+('work',)*3+('menu_count',)
POSITIVE=(0,6,7)
MIN_CASES=2

def state(rows,ctx,paid,remaining,cap):
    if ctx['kind']!='joint_evidence':raise ValueError('root state required')
    x=(ctx['size'],ctx['lower'],ctx['checked_upper'],ctx['provisional_upper'],paid,remaining,cap,len(rows))
    return validate_state(x)

def validate_state(x):
    x=tuple(x)
    if len(x)!=8 or any(type(v) is not int or v<0 for v in x) or any(x[i]<=0 for i in POSITIVE):
        raise ValueError('invalid quantitative state')
    n,lo,u,v,p,r,c,m=x
    if not lo<=min(u,v)<=max(u,v)<=n or p+r>c:raise ValueError('state bounds/accounting')
    return x

def state_grammar():
    fields=[('field',i) for i in range(len(SCHEMA))]
    yield from fields
    for i,j in combinations(range(len(fields)),2):
        if UNITS[i]==UNITS[j]:yield ('sub',fields[i],fields[j])
    for i in range(len(fields)):
        for j in POSITIVE:
            if i!=j and UNITS[i]==UNITS[j]:yield ('div',fields[i],fields[j])

# Independent base dimensions; root gain is a heuristic score, NOT an
# observed cardinality difference (lower-search uses an inverse gap).
# Work is an estimated proxy, upper is a cardinality. No numeric ID.
ACTION_UNITS=(None,(1,0,0),(0,1,0),(0,0,1))
def dimension(e):
    op,*args=e
    if op=='field':
        if len(args)!=1 or type(args[0]) is not int or not 0<=args[0]<4:return None
        return ACTION_UNITS[args[0]]
    if op=='neg' and len(args)==1:return dimension(args[0])
    if op not in ('add','sub','mul','div') or len(args)!=2:return None
    a,b=map(dimension,args)
    if a is None or b is None:return None
    if op in ('add','sub'):return a if a==b else None
    return tuple(x+y if op=='mul' else x-y for x,y in zip(a,b))

def action_grammar():
    return tuple(e for e in N.grammar() if dimension(e) is not None)

def crossings(data,ids,other):
    """Shared case identities within this same-horizon protocol; require
    strict evidence at distinct states on both sides, not two case cohorts."""
    ca={data[i]['case'] for i in ids};cb={data[i]['case'] for i in other}
    return sorted(ca&cb)

def split_support(n,data):
    g,_,_=read_name(n)
    if g is None:return dict(crossing_cases=[],leaf_cases=[sorted({d['case'] for d in data}),[]],leaf_pairs=[len(data),0])
    l=[i for i,d in enumerate(data) if L.literal(g[0],d['state'])<=g[1]]
    r=[i for i,d in enumerate(data) if L.literal(g[0],d['state'])>g[1]]
    return dict(crossing_cases=crossings(data,l,r),leaf_cases=[sorted({data[i]['case'] for i in a}) for a in (l,r)],leaf_pairs=[len(l),len(r)])

def validation_gate(candidate,uniform,data):
    support=split_support(candidate,data)
    a,b=empirical(candidate,data),empirical(uniform,data)
    per={k:[list(empirical(candidate,[d for d in data if d['case']==k])),
            list(empirical(uniform,[d for d in data if d['case']==k]))] for k in sorted({d['case'] for d in data})}
    reasons=[]
    if read_name(candidate)[0] is None:reasons.append('no_training_split')
    if len(support['crossing_cases'])<MIN_CASES:reasons.append('insufficient_validation_crossings')
    if not a<b:reasons.append('no_strict_validation_loss_improvement')
    if any(x[0][0]>x[1][0] for x in per.values()):reasons.append('validation_case_gap_loss_regression')
    return dict(accepted=not reasons,reasons=reasons,candidate=list(a),uniform=list(b),support=support,per_case=per)

def name(guard,left,right=None):
    if left not in action_grammar():raise ValueError('foreign scalar key')
    if guard is None:
        if right is not None:raise ValueError('constant with two keys')
    else:
        expr,cut=guard
        if expr not in tuple(state_grammar()) or type(cut) is not Fraction or right not in action_grammar():
            raise ValueError('foreign state predicate')
    b=('trajectory_preference_v1',SCHEMA,ACTION_UNITS,guard,left,right)
    return dict(name='trajectory_preference_'+Q.digest(b),definition=R.encode(b))

def read_name(n):
    b=R.decode(n['definition'])
    if len(b)!=6 or b[:3]!=('trajectory_preference_v1',SCHEMA,ACTION_UNITS) or n!=name(*b[3:]):raise ValueError('foreign state name')
    return b[3:]

def select_key(n,x):
    g,l,r=read_name(n);x=validate_state(x)
    return l if g is None or L.literal(g[0],x)<=g[1] else r

def attach(data,checkpoint,case,cap):
    if type(case) is not str or not case:raise ValueError('case grouping required')
    x=state(checkpoint['rows'],checkpoint['context'],checkpoint['prefix_paid'],checkpoint['remaining'],cap)
    return [dict(d,state=list(x),case=case) for d in data]

def validate(data):
    pairs=O.validate_labels(data);xs=[];seen={}
    for d in data:
        x=validate_state(d['state']);s=d['signature'];case=d['case']
        if not isinstance(s,str) or not s or not isinstance(case,str) or not case:raise ValueError('invalid observation identity')
        if s in seen and seen[s]!=(x,case):raise ValueError('inconsistent checkpoint')
        seen[s]=(x,case);xs.append(x)
    return pairs,tuple(xs)

def rank_query():
    i,p=T.var('_key'),T.var('_pair');pairs=T.param('_pairs');sg=T.param('_signs')
    wrong=sg[i][p[0]]>=0
    return T.minimum(i,T.param('_candidates'),T.wrap((T.total(p,pairs,p[1],wrong),T.total(p,pairs,p[2],wrong),
        T.count(p,pairs,wrong),T.count(p,pairs,sg[i][p[0]]==0),T.param('_sizes')[i],i)))

def empirical(n,data):
    pairs,xs=validate(data)
    score=[0]*4
    for (a,b,g,c),x in zip(pairs,xs):
        e=select_key(n,x);u,v=L.literal(e,a),L.literal(e,b)
        if u>=v:score[0]+=g;score[1]+=c;score[2]+=1
        if u==v:score[3]+=1
    return tuple(score)

def collisions(data):
    """Exact opposite strict requirements on the same ordered semantic
    profiles. With state included, this rules out any state-conditioned
    strict ordering of those profiles. Excludes nominal IDs."""
    prior={};out=[]
    for i,d in enumerate(data):
        a,b=tuple(d['winner'][1:]),tuple(d['loser'][1:]);x=tuple(d['state'])
        k=(x,a,b)
        if a==b:out.append([i,i])
        elif (x,b,a) in prior:out.append([prior[(x,b,a)],i])
        prior.setdefault(k,i)
    return out

def learn(runtime,data):
    pairs,xs=validate(data)
    if not pairs:raise ValueError('no strict observations')
    ex=action_grammar();ix=tuple((i,a,b) for i,(a,b,_,_) in enumerate(pairs));signs=[];trace=[]
    for e in ex:
        tid,ss=runtime.term(L.compare_query(e),{'_pairs':ix})
        bad,good=(frozenset(p[0] for p in s) for s in ss)
        sig=tuple(1 if i in bad else -1 if i in good else 0 for i in range(len(pairs)))
        exp=tuple((L.literal(e,a)>L.literal(e,b))-(L.literal(e,a)<L.literal(e,b)) for a,b,_,_ in pairs)
        if sig!=exp or bad&good:raise ValueError('foreign comparison')
        signs.append(sig);trace.append(dict(task=tid,expression=R.encode(e),signs=list(sig)))
    rank_cache={};rank_trace=[]
    sizes=tuple(L.complexity(e) for e in ex)
    def rank(indices):
        indices=tuple(sorted(indices))
        if indices in rank_cache:return rank_cache[indices]
        rr=tuple((i,pairs[i][2],pairs[i][3]) for i in indices)
        tid,score=runtime.term(rank_query(),{'_pairs':rr,'_signs':tuple(signs),'_candidates':tuple(range(len(ex))),'_sizes':sizes})
        ref=min((*N.loss((e,),[pairs[i] for i in indices]),sizes[j],j) for j,e in enumerate(ex))
        if score!=ref:raise ValueError('foreign leaf optimum')
        rank_cache[indices]=score;rank_trace.append(dict(task=tid,indices=list(indices),score=list(score)))
        return score
    allids=frozenset(range(len(pairs)));base=rank(allids)
    # For fixed split, each leaf optimum independently minimizes additive
    # lexicographic objective. Distinct case support guards against
    # splitting solely on one task; this is not statistical confidence.
    base_name=name(None,ex[base[-1]])
    candidates=[(*base[:4],0,base[4],-1,-1,base[-1],-1)]
    guards=[];gtrace=[];seen=set()
    x=T.var('_s');states=T.param('_states')
    for gi,e in enumerate(state_grammar()):
        values=sorted({L.literal(e,z) for z in xs})
        for ki,(a,b) in enumerate(zip(values,values[1:])):
            cut=(Fraction(a)+Fraction(b))/2
            q=T.setof(x,states,L.expression(e,x[1])<=T.param('_cut'))
            tid,res=runtime.term(q,{'_states':tuple(enumerate(xs)),'_cut':cut})
            ids=frozenset(v[0] for v in res)
            assert ids==frozenset(i for i,z in enumerate(xs) if L.literal(e,z)<=cut)
            other=allids-ids
            ca={data[i]['case'] for i in ids};cb={data[i]['case'] for i in other}
            # Identical partitions only require one ranked evaluation; retain
            # every concrete predicate because different functions may
            # generalize differently. Fixed expression order breaks ties.
            cross=sorted(ca&cb)
            eligible=len(cross)>=MIN_CASES
            rec=dict(task=tid,expression=R.encode(e),cut=R.encode(cut),left=sorted(ids),
                     case_counts=[len(ca),len(cb)],crossing_cases=cross,eligible=eligible)
            gtrace.append(rec)
            if not eligible:continue
            seen.add(ids);l,r=rank(ids),rank(other)
            objective=tuple(l[i]+r[i] for i in range(4))
            # Minimize empirical loss first, prefer no split at equal loss,
            # then total syntax size and fixed grammar/cut/leaf indices.
            # Same key in both leaves never beats the constant candidate.
            score=(*objective,1,L.complexity(e)+l[4]+r[4],gi,ki,l[-1],r[-1])
            candidates.append(score);guards.append((gi,ki,e,cut))
    c=T.var('_model')
    tid,score=runtime.term(T.minimum(c,T.param('_scores'),c),{'_scores':tuple(candidates)})
    if score!=min(candidates):raise ValueError('foreign model choice')
    if score[4]==0:chosen=base_name
    else:
        _,_,_,_,_,_,gi,ki,i,j=score
        e,cut=next((e,cut) for g,k,e,cut in guards if (g,k)==(gi,ki))
        chosen=name((e,cut),ex[i],ex[j])
    if empirical(chosen,data)!=score[:4] or empirical(base_name,data)!=base[:4]:raise ValueError('foreign model empirical loss')
    return dict(name=chosen,unconditional=base_name,score=list(score),unconditional_score=list(base),
        task=tid,pairs=len(pairs),states=len({d['signature'] for d in data}),cases=len({d['case'] for d in data}),
        scalar_components=len(ex),rejected_dimension_components=len(N.grammar())-len(ex),training_support=split_support(chosen,data),predicates=len(gtrace),eligible_predicates=len(guards),distinct_partitions=len(seen),
        ranked_subsets=len(rank_cache),ranked_leaf_candidates=len(rank_cache)*len(ex),component_evidence=trace,
        predicate_evidence=gtrace,leaf_evidence=rank_trace,
        unconditional_obstruction=N.missing_information(pairs),state_collisions=collisions(data))

def evaluate(runtime,n,rows,x):
    g,l,r=read_name(n);x=validate_state(x)
    gt=None;left=True
    if g is not None:
        gt,left=runtime.term(L.expression(g[0],T.param('_state'))<=T.param('_cut'),{'_state':x,'_cut':g[1]})
        if left!=(L.literal(g[0],x)<=g[1]):raise ValueError('foreign state predicate')
    e=l if left else r
    tid,b=N.choose(runtime,N.make_name((e,)),rows)
    return gt,tid,b,'left' if left else 'right'

class Controller(S.Controller):
    def __init__(self,runtime,n,scoped,prior,*a,**kw):
        read_name(n);self.state_name=deepcopy(n)
        super().__init__(runtime,scoped,prior,*a,**kw)
    def decide(self,rows,context):
        if context['kind']!='joint_evidence':return super().decide(rows,context)
        x=state(rows,context,self.paid(),self.remaining(),self.cost.work_cap)
        gt,tid,b,branch=evaluate(self.runtime,self.state_name,rows,x)
        fallback=None
        if len(b)>1:fallback,i=L.choose(self.runtime,self.prior,[r for r in rows if r[0] in b])
        else:i=next(iter(b))
        self.decisions.append(dict(task=tid,guard_task=gt,context=context,rows=[list(r) for r in rows],
            state=list(x),chosen=i,preferred=sorted(b),branch=branch,fallback_task=fallback,
            policy=self.state_name['name'],paid=self.paid(),remaining=self.remaining()))
        return i

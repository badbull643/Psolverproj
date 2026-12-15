"""V163. Infer a finite lexicographic decision procedure from choices.

The teacher supplies observations, NOT its scoring expression. Each pair
(winner, rejected alternative) is an exact preference obligation to imitate.
Ordinary T tasks evaluate supplied primitive compositions and select a key
which resolves outstanding obligations without reversing one. A named policy
is a portable definition, not a proof of global optimality or future utility.
"""
from fractions import Fraction
from copy import deepcopy
from . import terms as T, reasoning as R, task_population as Q
from . import evidence_allocation as E


def schema(width,positive):
    if type(width) is not int or not 2<=width<=8:raise ValueError('width cap')
    positive=tuple(positive)
    if any(type(i) is not int or not 0<=i<width for i in positive) or tuple(sorted(set(positive)))!=positive:
        raise ValueError('noncanonical positive columns')
    return width,positive


def validated_rows(rows,width,positive):
    rows=tuple(tuple(r) for r in rows)
    if not rows or any(len(r)!=width or any(type(x) is not int for x in r) or any(r[i]<=0 for i in positive) for r in rows):
        raise ValueError('invalid numeric offer rows')
    if len({r[0] for r in rows})!=len(rows):raise ValueError('nonunique row identity')
    return rows


def grammar(width,positive):
    """Bounded generic scalar grammar: fields, negation and binary arithmetic.
    Only a schema-declared positive column may be a divisor. No score, scales,
    target-dependent constants or V162 choice code are part of the alphabet.
    """
    width,positive=schema(width,positive)
    fields=[('field',i) for i in range(width)]
    for f in fields:yield f;yield ('neg',f)
    for op in ('add','sub','mul','div'):
        for a in fields:
            for b in fields:
                if op=='div' and b[1] not in positive:continue
                if op in ('add','mul') and b[1]<a[1]:continue
                if op=='sub' and a==b:continue
                e=(op,a,b);yield e;yield ('neg',e)


def expression(e,x):
    op,*args=e
    if op=='field':return x[args[0]]
    if op=='neg':return -expression(args[0],x)
    a,b=(expression(v,x) for v in args)
    if op=='add':return a+b
    if op=='sub':return a-b
    if op=='mul':return a*b
    if op=='div':return a/b
    raise ValueError('unknown expression')


def literal(e,x):
    op,*args=e
    if op=='field':return x[args[0]]
    if op=='neg':return -literal(args[0],x)
    a,b=(literal(v,x) for v in args)
    if op=='add':return a+b
    if op=='sub':return a-b
    if op=='mul':return a*b
    if op=='div':return Fraction(a,b)
    raise ValueError('unknown expression')


def complexity(e):return 1 if e[0]=='field' else 1+sum(complexity(x) for x in e[1:])


def obligations(observations,width,positive):
    out=set()
    for rows,chosen in observations:
        rows=validated_rows(rows,width,positive)
        if type(chosen) is not int or chosen not in {r[0] for r in rows}:raise ValueError('missing choice')
        winner=next(r for r in rows if r[0]==chosen)
        out.update((winner,r) for r in rows if r!=winner)
    return tuple(sorted(out))


def compare_query(e):
    p=T.var('_pair');pairs=T.param('_pairs')
    a,b=expression(e,p[1]),expression(e,p[2])
    return T.wrap((T.setof(p,pairs,b<a),T.setof(p,pairs,a<b)))


def selection_query():
    # Actual masks computed by the candidate term tasks; a new ordinary term
    # solves the next finite lexicographic-key subproblem. A chosen component
    # must not reverse any still-unresolved obligation.
    c,p=T.var('_candidate'),T.var('_p')
    u=T.param('_remaining');rows=T.param('_candidates')
    count=T.count(p,u,T.member(p,c[3]))
    return T.minimum(c,rows,T.wrap((-count,c[1],c[0])),
                     T.forall(p,u,~T.member(p,c[2])) & (count>0))


def make_name(width,positive,keys):
    width,positive=schema(width,positive);keys=tuple(keys)
    allowed=set(grammar(width,positive))
    if not keys or len(keys)>width or len(set(keys))!=len(keys) or any(k not in allowed for k in keys):raise ValueError('invalid policy definition')
    body=(width,positive,keys,0)  # explicit, supplied identity tie breaker
    return {'name':'preference_'+Q.digest(body),'definition':R.encode(body)}


def read_name(name):
    body=R.decode(name['definition']);width,positive,keys,tie=body
    if tie!=0 or name!=make_name(width,positive,keys):raise ValueError('foreign policy name')
    return width,positive,keys


def key_for(keys,row):return tuple(literal(e,row) for e in keys)+(row[0],)


def learn(runtime,observations,width,positive):
    """Greedy resolution is constructive, sound on the observed obligations,
    not complete under the width cap and not a claim about best policies.
    Candidate construction, scoring, and finite selection are exposed.
    """
    width,positive=schema(width,positive)
    pairs=obligations(observations,width,positive)
    if not pairs:return {'status':'no_information','name':None,'pairs':0,'candidates':0,'steps':[]}
    indexed=tuple((i,a,b) for i,(a,b) in enumerate(pairs));candidates=[];trace=[]
    expressions=tuple(grammar(width,positive))
    for i,e in enumerate(expressions):
        task,sets=runtime.term(compare_query(e),{'_pairs':indexed})
        bad,good=(frozenset(p[0] for p in part) for part in sets)
        expected=(frozenset(j for j,(a,b) in enumerate(pairs) if literal(e,b)<literal(e,a)),
                  frozenset(j for j,(a,b) in enumerate(pairs) if literal(e,a)<literal(e,b)))
        if (bad,good)!=expected:raise ValueError('foreign candidate evidence')
        candidates.append((i,complexity(e),bad,good))
        trace.append({'task':task,'expression':R.encode(e),'bad':sorted(bad),'good':sorted(good)})
    remaining=frozenset(range(len(pairs)));steps=[];keys=[]
    while remaining and len(keys)<width:
        task,result=runtime.term(selection_query(),{'_remaining':remaining,'_candidates':tuple(candidates)})
        options=[(-len(remaining&g),size,i) for i,size,b,g in candidates if not remaining&b and remaining&g]
        expected=min(options) if options else None
        if result!=expected:raise ValueError('foreign key choice')
        if result is None:break
        i=result[-1];remaining=remaining-candidates[i][3];keys.append(expressions[i])
        steps.append({'task':task,'expression':R.encode(expressions[i]),'resolved':-result[0],'remaining':len(remaining)})
    name=make_name(width,positive,keys) if not remaining else None
    if name is not None and any(not key_for(keys,a)<key_for(keys,b) for a,b in pairs):raise ValueError('preference reconstruction failed')
    return {'status':'reconstructed' if name else 'unresolved','name':name,'pairs':len(pairs),
            'unresolved':len(remaining),'candidates':len(expressions),'pair_evaluations':len(pairs)*len(expressions),
            'steps':steps,'candidate_evidence':trace,'support':Q.digest(pairs)}


def choose(runtime,name,rows):
    width,positive,keys=read_name(name);rows=validated_rows(rows,width,positive)
    x=T.var('_offer');query=T.minimum(x,T.param('_offers'),T.wrap(tuple(expression(k,x) for k in keys)+(x[0],)))
    task,score=runtime.term(query,{'_offers':rows})
    expected=min(key_for(keys,r) for r in rows)
    if score!=expected:raise ValueError('foreign learned decision')
    return task,score[-1]


class Controller(E.Controller):
    """Same root, local and source workers; only the actual choice term differs.
    Independent literal guards and mathematical witness/DAG checks are intact.
    No fallback to the teacher if the learned rule makes a bad decision.
    """
    def __init__(self,runtime,name,*args,**kw):
        if read_name(name)[:2]!=(4,(2,)):raise ValueError('incompatible acquisition schema')
        self.preference_name=deepcopy(name)
        super().__init__(runtime,*args,**kw)
    def decide(self,rows,context):
        task,i=choose(self.runtime,self.preference_name,rows)
        self.decisions.append(dict(task=task,context=context,rows=[list(x) for x in rows],chosen=i,
                                   policy=self.preference_name['name'],paid=self.paid(),remaining=self.remaining()))
        return i

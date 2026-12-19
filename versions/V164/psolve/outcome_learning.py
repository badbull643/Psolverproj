"""V164: counterfactual evidence-action evaluation and finite outcome learning.

Use existing deterministic root worker, proof replay and V163 portable
preference expressions. A restart from the same input and identical policy
prefix implements an intervention, not a cloned generator. Training runs
pay for every complete restarted continuation, including repeated prefixes.
Only independently verified final intervals may label action preferences.
"""
from copy import deepcopy
import time
from . import preference_learning as L, evidence_allocation as E, recursive_bounds as D
from . import terms as T, reasoning as R, task_population as Q, bound_composition as B


def frontier(s):
    if s is None:return None
    b=getattr(s,'bound',None)
    return dict(type=type(s).__name__,n=s.n,edges=s.edges,best=s.best,seen=sorted(s.seen),
                serial=s.serial,heap=s.heap,degree=sorted(s.degree.items()),nodes=s.nodes,
                pops=s.pops,greedy_calls=s.greedy_calls,stop=s.stop,
                bound=None if b is None else dict(kind=type(b).__name__,binding=b.binding,
                                                  upper=b.root_upper,calls=getattr(b,'calls',None)))


def fingerprint(c,rows,context,case_binding):
    """Check accessible state at a replayed decision boundary. Covers and
    task specs bind compiled bounds; frontier heaps/seen state are explicit.
    The generator's local variables are reconstructed by deterministic replay,
    not claimed to be serialized/portable. Meta wall/CPU timings excluded.
    """
    cont=[]
    for i,r in c.pop.records.items():
        k=r.spec[Q.KIND];s=r.continuation
        if s is None:continue
        if k=='evidence_lane':
            session,requested,quantum=s
            cont.append((i,k,requested,quantum,frontier(session)))
        elif k=='recursive_bound':
            bound,session=s
            cont.append((i,k,frontier(session),None if bound is None else (type(bound).__name__,bound.binding,bound.root_upper,getattr(bound,'calls',None))))
        else:raise ValueError('unfingerprintable continuation')
    z=dict(binding=case_binding,rows=rows,context=context,paid=c.paid(),remaining=c.remaining(),reserve=c.reserve,
           usage=dict(c.usage),verifier_usage=dict(c.verifier.usage),verified=sorted(c.verifier.memo.items()),
           feedback=sorted(c.feedback.items()),nodes=c.nodes,jobs=sorted(c.jobs.items()),
           events=c.events,decisions=c.decisions,root_decisions=c.root_decisions,
           population=R.encode(c.pop.snapshot()),population_events=c.pop.events,continuations=cont,
           tick=c.pop.tick,duplicates=c.pop.duplicates,work=c.pop.work)
    wire=B.canonical(z)
    from hashlib import sha256
    return sha256(wire.encode()).hexdigest(),len(wire.encode())


class InterventionController(L.Controller):
    """Same continuation policy before and after a single forced choice.
    Capture only the first bounded number of nontrivial root opportunities.
    A fork has to reproduce the exact recorded deterministic prefix.
    """
    def __init__(self,runtime,name,case_binding,*args,capture=0,intervention=None,**kw):
        super().__init__(runtime,name,*args,**kw)
        if type(capture) is not int or not 0<=capture<=8:raise ValueError('capture cap')
        if intervention is not None and capture:raise ValueError('baseline or intervention, not both')
        self.case_binding=case_binding;self.capture=capture;self.intervention=deepcopy(intervention)
        self.checkpoints=[];self.intervened=None;self.fingerprint_bytes=0;self.fingerprint_seconds=0.0
    def frame(self,rows,context):
        t=time.monotonic();digest,size=fingerprint(self,rows,context,self.case_binding)
        self.fingerprint_seconds+=time.monotonic()-t;self.fingerprint_bytes+=size
        return dict(index=len(self.decisions),signature=digest,bytes=size,rows=[list(r) for r in rows],
                    context=deepcopy(context),prefix_paid=self.paid(),prefix_choices=[d['chosen'] for d in self.decisions])
    def decide(self,rows,context):
        rows=L.validated_rows(rows,4,(2,));index=len(self.decisions);p=self.intervention
        if p is not None and index<p['index']:
            i=super().decide(rows,context)
            if i!=p['prefix_choices'][index]:raise ValueError('replay action prefix differs')
            return i
        if p is not None and index==p['index']:
            frame=self.frame(rows,context)
            if any(frame[k]!=p[k] for k in ('index','signature','rows','context','prefix_paid','prefix_choices')):
                raise ValueError('counterfactual state differs')
            forced=p['forced'];x=T.var('_action')
            # The intervention itself is an actual term task, not an injected
            # mathematical result. It selects an existing offered identifier.
            task,chosen=self.runtime.term(T.minimum(x,T.param('_rows'),x[0],x[0]==T.param('_forced')),
                                          {'_rows':rows,'_forced':forced})
            if forced==p['chosen'] or chosen!=forced or forced not in {r[0] for r in rows}:raise ValueError('invalid alternative')
            self.decisions.append(dict(task=task,context=context,rows=[list(r) for r in rows],chosen=chosen,
                                       policy=self.preference_name['name'],forced=True,paid=self.paid(),remaining=self.remaining()))
            self.intervened=dict(frame,chosen=chosen,task=task)
            return chosen
        should_capture=(context.get('kind')=='joint_evidence' and len(rows)>1 and len(self.checkpoints)<self.capture)
        q=self.frame(rows,context) if should_capture else None
        i=super().decide(rows,context)
        if q is not None:self.checkpoints.append(dict(q,chosen=i))
        return i


def result_cost(record,prefix_paid):
    """Lexicographic, supplied evaluation objective: checked residual width,
    then continuation proxy. A smaller width dominates all work differences.
    Cannot create a checked bound; caller independently verifies certificate.
    """
    v=record['verified'];lo,hi=v['lower'],v['upper'];paid=record['paid']
    if any(type(x) is not int for x in (lo,hi,paid,prefix_paid)) or not 0<=lo<=hi or not 0<=prefix_paid<=paid:
        raise ValueError('invalid checked result accounting')
    return hi-lo,paid-prefix_paid


def labels(checkpoint,baseline,alternatives):
    """All pairwise measured preferences among sampled actions at one exact
    prefix, not merely incumbent vs challenger. Exact ties abstain. No
    preference is derived from predicted gains or the continuation policy.
    """
    rows={r[0]:tuple(r) for r in L.validated_rows(checkpoint['rows'],4,(2,))}
    samples=[(checkpoint['chosen'],result_cost(baseline,checkpoint['prefix_paid']))]
    for r in alternatives:
        f=r['intervened']
        if f is None or any(f[k]!=checkpoint[k] for k in ('index','signature','rows','context','prefix_paid','prefix_choices')):
            raise ValueError('foreign measured continuation')
        samples.append((f['chosen'],result_cost(r,checkpoint['prefix_paid'])))
    if len({i for i,_ in samples})!=len(samples) or any(i not in rows for i,_ in samples):raise ValueError('invalid measured actions')
    better=[];ties=[]
    for j,(i,a) in enumerate(samples):
        for k,b in samples[j+1:]:
            if a==b:ties.append(dict(actions=[i,k],outcome=list(a)));continue
            (win,w),(lose,l)=((i,a),(k,b)) if a<b else ((k,b),(i,a))
            better.append(dict(signature=checkpoint['signature'],winner=list(rows[win]),loser=list(rows[lose]),
                               winner_outcome=list(w),loser_outcome=list(l),gap_loss=l[0]-w[0],
                               work_loss=l[1]-w[1] if l[0]==w[0] else 0))
    return better,ties


def validate_labels(data):
    out=[]
    for d in data:
        a,b=L.validated_rows((d['winner'],d['loser']),4,(2,));w,l=map(tuple,(d['winner_outcome'],d['loser_outcome']))
        if len(w)!=2 or len(l)!=2 or any(type(x) is not int or x<0 for x in (*w,*l)) or not w<l:raise ValueError('invalid measured ordering')
        g,c=l[0]-w[0],l[1]-w[1] if l[0]==w[0] else 0
        if (g,c)!=(d['gap_loss'],d['work_loss']):raise ValueError('foreign regret weights')
        out.append((a,b,g,c))
    return tuple(out)


def loss(keys,pairs):
    """Empirical regret on the sampled paired outcomes, not actual global
    regret of running a learned policy. Repeated pairs count as observations.
    """
    wrong=[p for p in pairs if L.key_for(keys,p[0])>L.key_for(keys,p[1])]
    return (sum(p[2] for p in wrong),sum(p[3] for p in wrong),len(wrong))


def rank_query():
    q,p=T.var('_policy'),T.var('_pair');pairs=T.param('_pairs');signs=T.param('_signs')
    s1=signs[q[0]][p[0]];s2=T.if_(q[1]>=0,signs[q[1]][p[0]],0)
    sign=T.if_(s1!=0,s1,T.if_(s2!=0,s2,p[3]));wrong=sign>0
    return T.minimum(q,T.param('_policies'),T.wrap((T.total(p,pairs,p[1],wrong),T.total(p,pairs,p[2],wrong),
                          T.count(p,pairs,wrong),q[2],q[0],q[1])))


def learn(runtime,data):
    """Exhaustive finite empirical regret minimization over the prior V163
    scalar grammar of one/two ordered distinct keys + declared ID fallback.
    First evaluate each elementary component in ACTUAL T term tasks; factor
    their finite comparison signatures, then solve a common T objective over
    the 6400 composed candidates. Independent literal full enumeration checks
    selected score. No V163 score expression passed to learning.
    """
    pairs=validate_labels(data)
    if not pairs:return dict(status='no_measured_preference',name=None,pairs=0)
    exprs=tuple(L.grammar(4,(2,)));indexed=tuple((j,p[0],p[1]) for j,p in enumerate(pairs));signs=[];trace=[]
    for e in exprs:
        task,sets=runtime.term(L.compare_query(e),{'_pairs':indexed})
        bad,good=(frozenset(p[0] for p in part) for part in sets)
        actual=tuple(1 if j in bad else -1 if j in good else 0 for j in range(len(pairs)))
        expected=tuple((L.literal(e,a)>L.literal(e,b))-(L.literal(e,a)<L.literal(e,b)) for a,b,_,_ in pairs)
        if actual!=expected or bad&good:raise ValueError('foreign outcome component evidence')
        signs.append(actual);trace.append(dict(task=task,expression=R.encode(e),signs=list(actual)))
    candidates=tuple((i,j,L.complexity(exprs[i])+(0 if j<0 else L.complexity(exprs[j])))
                    for i in range(len(exprs)) for j in (-1,*range(len(exprs))) if j!=i)
    data=tuple((j,g,c,1 if a[0]>b[0] else -1) for j,(a,b,g,c) in enumerate(pairs))
    task,score=runtime.term(rank_query(),{'_pairs':data,'_signs':tuple(signs),'_policies':candidates})
    def keys(i,j):return (exprs[i],) if j<0 else (exprs[i],exprs[j])
    # Independent enumeration derives each candidate loss from original
    # measured pair rows and the literal scalar evaluator, not sign matrix.
    expected=min((*loss(keys(i,j),pairs),size,i,j) for i,j,size in candidates)
    if score!=expected:raise ValueError('foreign empirical optimum')
    _,_,_,_,i,j=score;name=L.make_name(4,(2,),keys(i,j))
    return dict(status='finite_empirical_optimum',name=name,pairs=len(pairs),components=len(exprs),candidates=len(candidates),
                component_pair_evaluations=len(exprs)*len(pairs),policy_pair_evaluations=len(candidates)*len(pairs),
                score=list(score),task=task,component_evidence=trace)

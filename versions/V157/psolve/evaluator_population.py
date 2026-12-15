"""V153 general task evaluator adapter. Base admission/dispatch/proofs
unchanged; existing symbolic queries still have independent literal checks."""
from . import reference_population as P, task_population as Q, task_capabilities as K, terms as T, reasoning as R, shared_evaluator as E

class CapabilitiesMixin:
    def term(self,d,ins,continuation,spent):
        names=dict(d[Q.OPTIONS]).get('input_names',())
        if len(names)!=len(ins):return Q.Step('failed',1,result={'error':'input binding count mismatch'},public=('unsupported',))
        env=dict(d[Q.ENV]);env.update((k,v.public) for k,v in zip(names,ins))
        v=self.pop.evaluator.evaluate_wire(d[Q.GOAL],env);data=R.encode(v)
        emits=dict(d[Q.OPTIONS]).get('emit',False)
        if emits and (type(v) not in (tuple,frozenset) or any(type(x) is not tuple for x in v)):
            return Q.Step('failed',1,result={'error':'non-descriptor emission'},public=('failed',))
        emit=tuple(sorted(v,key=self.request_identity)) if emits else ()
        return Q.Step('done',1,result={'value':data},public=v,emit=emit)

class Capabilities(CapabilitiesMixin,P.ReferenceCapabilities):
    pass

class Population(P.ReferencePopulation):
    def __init__(self,*args,evaluator_mode='shared',evaluate_ready=True,eval_limits=None,**kw):
        super().__init__(*args,**kw);self.evaluator=E.Evaluator(evaluator_mode,**(eval_limits or {}));self.evaluate_ready=evaluate_ready
    def ready(self,scope=None):
        if not self.evaluate_ready:return super().ready(scope)
        rows=self.snapshot();q=Q.ready_query(scope);r=self.evaluator.evaluate(q,{'_population':rows})
        if r!=frozenset(Q.direct_ready(rows,scope)):raise ValueError('ready relation mismatch')
        return tuple(sorted(r,key=lambda row:row[Q.ORDER]))
    def choice(self,rows,scope=None):
        env={'_population':rows};q=Q.choice_query(scope);v=self.evaluator.evaluate(q,env)
        w=T.var('_chosen')
        witness=T.exists(w,Q.ready_query(scope),T.wrap((w[Q.LAST],w[Q.ORDER],w[Q.ID]))==T.wrap(v))
        if (v is not None)!=bool(self.evaluator.evaluate(witness,env)):raise ValueError('selection witness mismatch')
        return None if v is None else v[2]
    def advance(self,ceiling,scope=None,symbolic=True):
        if not self.evaluate_ready:return super().advance(ceiling,scope,symbolic)
        if type(ceiling) is not int or not self.tick<=ceiling<=self.max_steps:raise ValueError('invalid cumulative transition ceiling')
        while self.tick<ceiling:
            rows=self.snapshot();eligible=Q.direct_ready(rows,scope)
            direct=min(eligible,key=lambda r:(r[Q.LAST],r[Q.ORDER],r[Q.ID]))[Q.ID] if eligible else None
            i=self.choice(rows,scope) if symbolic else direct
            if i!=direct:raise ValueError('symbolic selection differs from literal control')
            if i is None:return 'quiescent'
            self.step(i)
        return 'transition_cutoff'
    def report(self):return {**super().report(),'evaluator':self.evaluator.report(),'evaluate_ready':self.evaluate_ready}

def runtime(limits,library,evaluator_mode='shared',evaluate_ready=True,**kw):
    c=Capabilities(limits,library);p=Population(c.handlers(),limits['max_objects'],limits['max_depth'],limits['max_steps'],
        evaluator_mode=evaluator_mode,evaluate_ready=evaluate_ready,**kw);c.pop=p;return p

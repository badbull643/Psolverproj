"""Adapters for previous engine operations. All task kinds share Population.
Boundary: handlers are explicit existing capabilities, not discovered verbs.
"""
from . import task_population as Q,terms as T,reasoning as R,compose_agenda as A
from . import symbolic_control as M,budget_naming as B,proof_activation as G,resumable_optimization as O,projection as P

class Capabilities:
    def __init__(self,limits,library):
        self.limits=dict(limits);self.library=library
    def registry(self,a):
        if a=='primitive':return B.Registry()
        if a=='intermediate':return B.Registry(self.library['base'])
        if a=='hierarchical':return M.Hierarchy(self.library['base'],[v['fragment'] for v in self.library['hierarchy']])
        raise ValueError('unknown alphabet')
    def handlers(self):
        return dict(term=self.term,represent=self.represent,proof=self.proof,optimize=self.optimize)
    def request_identity(self,d):return Q.digest(d)
    def term(self,d,ins,continuation,spent):
        names=dict(d[Q.OPTIONS]).get('input_names',())
        if len(names)!=len(ins):return Q.Step('failed',1,result={'error':'input binding count mismatch'},public=('unsupported',))
        env=dict(d[Q.ENV]);env.update((k,v.public) for k,v in zip(names,ins))
        v=T.fast(Q.decode_goal(d))(env);data=R.encode(v)
        emits=dict(d[Q.OPTIONS]).get('emit',False)
        if emits and (type(v) not in (tuple,frozenset) or any(type(x) is not tuple for x in v)):
            return Q.Step('failed',1,result={'error':'non-descriptor emission'},public=('failed',))
        emit=tuple(sorted(v,key=self.request_identity)) if emits else ()
        return Q.Step('done',1,result={'value':data},public=v,emit=emit)
    def represent(self,d,ins,continuation,spent):
        opt=dict(d[Q.OPTIONS]);limit=opt['limit'];quantum=self.limits['quantum']
        if type(limit) is not int or not 1<=limit<=100000:raise ValueError('invalid representation cap')
        if ins:return Q.Step('failed',0,result={'error':'representation inputs must be explicit goal/environment'})
        if continuation is None:
            try:c=A.context(Q.decode_goal(d),dict(d[Q.ENV]),self.limits['assignment_cap'])
            except (A.Unsupported,ValueError,TypeError) as e:return Q.Step('failed',0,result={'error':str(e)},public=('unsupported',))
            arms=opt.get('arms',('primitive',))
            p=M.LivePortfolio([c],{a:(lambda a=a:self.registry(a)) for a in arms},self.limits,self.limits['pause_policy'])
            p.alloc=M.RoundRobinAllocation(self.limits['pause_policy'],arms,quantum)
        else:p=continuation
        stop=p.advance(min(limit,spent+quantum),force=opt.get('force',False))
        used=p.alloc.spent-spent
        if stop=='trial_cutoff' and p.alloc.spent<limit:
            return Q.Step('pending',used,p,public=('represent',M.score(p.alloc.best),stop))
        best=p.alloc.best
        if best is None:return Q.Step('failed',used,p,result={'stop':stop,'steps':p.steps,'checked':p.checked},public=('no_checked_representation',))
        program=A.distill(p.cs[0],R.decode(best['expanded']))
        cert=p.checked[program['name']]['checks'][0]['certificate']
        result=dict(certificate=cert,best=best,steps=p.steps,decisions=p.alloc.decisions,checked=p.checked,stop=stop,spent=p.alloc.spent)
        return Q.Step('done',used,p,result,('represent',M.score(best),stop,Q.result_digest(cert)))
    def proof(self,d,ins,continuation,spent):
        if len(ins)!=1 or 'certificate' not in ins[0].result:return Q.Step('failed',0,result={'error':'checked representation required'})
        cert=ins[0].result['certificate'];diag=G.extremal(cert)
        r=dict(certificate=cert,diagnostic=diag)
        return Q.Step('done',1,result=r,public=('proof',diag['exact_family'],diag['candidate_rows'],diag['frontier_rows'],Q.result_digest(cert)))
    def optimize(self,d,ins,continuation,spent):
        if len(ins)!=1 or 'certificate' not in ins[0].result:return Q.Step('failed',0,result={'error':'checked representation required'})
        cert=ins[0].result['certificate'];opt=dict(d[Q.OPTIONS]);limit=opt['limit'];quantum=opt['quantum']
        if continuation is None:
            try:s=O.VerifiedMaximumSession(cert,self.limits['restarts'],self.limits['seed'])
            except P.Unsupported as e:return Q.Step('failed',0,result={'error':str(e)},public=('unsupported',))
        else:s=continuation
        cap=min(limit,spent+quantum);res=s.advance(cap);used=(s.session.nodes if s.session else 0)-spent
        done=res['status']!='bounded_unresolved' or spent+used>=limit or (s.session and s.session.stop=='exhausted')
        public=('optimize',res['status'],res['lower'],res['upper'])
        return Q.Step('done' if done else 'pending',used,s,dict(certificate=cert,solve=res,cap=cap) if done else None,public)

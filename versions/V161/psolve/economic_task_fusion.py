"""Opt-in economic admission around V148 independently checked commit.

The learned name proposes; the existing exact request/result guard and
FusionCapabilities still control mutation. A short cheap lookahead
rejects locally unprofitable groups before computing a full query.
"""
from . import learned_task_fusion as D,lane_tasks as L,lane_task_fusion as F,task_population as Q,reasoning as R,symbolic_control as M

class EconomicLanePopulation(D.LearnedLanePopulation):
    def __init__(self,cs,arms,limits,library,mode,policy,fallback_name):
        name=policy['name'] or fallback_name
        super().__init__(cs,arms,limits,library,mode,name)
        self.policy=policy;self.gates=[];self.active=policy['view']=='leading' and policy['name'] is not None
        if type(policy['min_prefix']) is not int or not 3<=policy['min_prefix']<=self.window:raise ValueError('invalid economic floor')
    def try_fuse(self,index,l):
        pid=Q.digest(l.request)
        if pid not in self.pop.records or not F.negative(self.pop.records[pid]):return False
        # No new proof check, no query, no dispatch when globally uneconomic.
        if not self.active:
            self.gates.append(dict(lane=index,admit=False,reason='acquisition_forecast'));return False
        floor=self.policy['min_prefix'];n=0
        for v in l.candidates[l.pos:l.pos+floor]:
            if not M.better(M.score(v),M.score(l.best)):break
            d=L.proof_descriptor(self.co,R.decode(v['expanded']),1);k=Q.digest(d);r=self.pop.records.get(k)
            if r is None or r.spec!=d or not F.negative(r):break
            n+=1
        if n<floor:
            self.gates.append(dict(lane=index,admit=False,reason='local_transition_floor',probe=n));return False
        self.gates.append(dict(lane=index,admit=True,reason='estimated_positive',probe=n))
        # Authoritative V148 query and independent full exact guard. The
        # cheap probe is only a decision on whether to invest in it.
        return super().try_fuse(index,l)

"""Explicit opt-in V154 adapter. No new task kind, descriptor or guard."""
from . import evaluator_population as EP,evaluator_lane_population as EL,region_learning as L

def runtime(limits,library,evaluate_ready=True,learn_limits=None,eval_limits=None,**kw):
    p=EP.runtime(limits,library,evaluator_mode='coarse_plan',evaluate_ready=evaluate_ready,eval_limits=eval_limits,**kw)
    p.evaluator=L.Adaptive(**(learn_limits or {}),**(eval_limits or {}))
    return p

class Population(EL.Population):
    def __init__(self,cs,arms,limits,library,mode,policy,fallback_name):
        super().__init__(cs,arms,limits,library,mode,policy,fallback_name)
        self.pop.evaluator=L.Adaptive(**limits.get('learn_limits',{}),**limits.get('eval_limits',{}))

"""V155 opt-in actual term and lane populations, no new task kinds."""
from . import evaluator_population as EP,evaluator_lane_population as EL,factor_learning as F
def runtime(limits,library,evaluate_ready=True,learn_limits=None,eval_limits=None,**kw):
    p=EP.runtime(limits,library,evaluator_mode='coarse_plan',evaluate_ready=evaluate_ready,eval_limits=eval_limits,**kw)
    p.evaluator=F.Adaptive(**(learn_limits or {}),**(eval_limits or {}))
    return p
class Population(EL.Population):
    def __init__(self,cs,arms,limits,library,mode,policy,fallback_name):
        super().__init__(cs,arms,limits,library,mode,policy,fallback_name)
        self.pop.evaluator=F.Adaptive(**limits.get('learn_limits',{}),**limits.get('eval_limits',{}))

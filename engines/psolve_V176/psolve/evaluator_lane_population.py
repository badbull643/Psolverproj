"""Opt-in V153 actual lane tasks, same V152 controller/proof guards."""
from . import reference_lane_population as J, evaluator_population as E, lane_tasks as L, task_names as N
class Capabilities(E.CapabilitiesMixin,J.Capabilities):pass
class Population(J.Population):
    def __init__(self,cs,arms,limits,library,mode,policy,fallback_name):
        c=Capabilities(limits,library)
        p=E.Population(c.handlers(),limits['max_objects'],limits['max_depth'],limits['max_steps'],
            object_cap=limits.get('task_object_cap',32768),alias_cap=limits.get('task_alias_cap',32768),wire_cap=limits.get('task_wire_cap',4194304),
            share_rows=limits.get('task_share_rows',True),cache_validation=limits.get('task_cache_validation',True),
            evaluator_mode=limits.get('eval_mode','shared'),evaluate_ready=limits.get('eval_ready',True),eval_limits=limits.get('eval_limits'))
        c.pop=p;L.LanePopulation.__init__(self,cs,arms,limits,library,mode,shared=(c,p))
        self.policy=policy;self.name=policy['name'] or fallback_name;self.query=N.named_query(self.name) if self.name is not None else None
        self.active=policy['view']=='leading' and policy['name'] is not None
        self.window=limits['fusion_window'];self.fusions=[];self.calls=[];self.gates=[]
        self.use_templates=limits.get('task_templates',False);self._templates={}
        if type(policy['min_prefix']) is not int or not 3<=policy['min_prefix']<=self.window:raise ValueError('invalid economic floor')

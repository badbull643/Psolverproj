"""In-session cumulative structural learning.

V175 disjoint task identity/curriculum discipline and V190/V205 shared
dependency/definition machinery. A session starts cold and receives literal
tasks only. No preloaded library, teacher, scorer or mathematical answer.
The primary independent-case wrapper deliberately does not use transfer.
"""
from . import discovery as D, base_engine as B, proof_rules as Q
from . import base_objects as O
from .program_kernel import Invalid
class Curriculum:
    def __init__(self,a,m,config):
        self.a,self.m,self.config=a,m,config
        self.previous=None;self.seen=set();self.history=[]
    def run(self,d):
        a=self.a;m=self.m;t=B.mission_task(a,d)
        if t in self.seen:raise Invalid('curriculum task overlap')
        self.seen.add(t)
        en=D.Discovery(a,m,t,self.config);en.initialize()
        inherited_programs=inherited_definitions=0
        if self.previous is not None:
            # Actual checked objects from this same live arena/session only.
            # No serialized external catalogue may be loaded with this API.
            old=self.previous
            en.learn=old.learn
            en.growth.inherit(old.growth)
            inherited_programs=len(en.learn.entries);inherited_definitions=len(en.growth.defs)
        en.log(dict(status='curriculum_task_start',inherited_programs=inherited_programs,inherited_definitions=inherited_definitions,paid=m.paid))
        while en.status=='searching':en.expand()
        if en.status=='certificate_candidate':
            Q.replay(a,m,en.root,en.certificate)
            # The finished source proof is now verified and may become an
            # endogenous example for subsequent tasks in this live session.
            for entry in en.learn.observe(en.certificate):
                en.log(dict(status='curriculum_acquired_capability',entry=a.pack(entry),paid=m.paid))
            entry=en.growth.observe(en.certificate)
            if entry is not None:en.log(dict(status='curriculum_acquired_definition',entry=a.pack(entry),paid=m.paid))
        self.previous=en;self.history.append(en)
        return en

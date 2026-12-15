"""Live opt-in V151 adapter. Carry exact syntax references across requests.

The agenda and V150 whole-grant guard remain unchanged. The candidate
source record is mutable for compatibility: sealed wire snapshots are
compared at every access, never trusted merely because a Python id matches.
"""
from copy import deepcopy
import time
from . import structural_identity as I, reference_evidence as E, shared_task_evidence as S, lane_tasks as L, task_population as Q, task_names as N

def wire(value):
    # Agenda expressions encode only tuple/list structure and string leaves.
    # Reject other payloads rather than use Python's broad numeric equality.
    if type(value) is str:return value
    if type(value) is list:return tuple(wire(x) for x in value)
    raise ValueError('unexpected mutable agenda syntax')

class StructuralLane(S.EvidenceLane):
    def __init__(self,cs,reg,limits,store,cohort,lane_id):
        super().__init__(cs,reg,limits,store,cohort,lane_id)
        self.refs={};self.ref_cap=limits.get('candidate_ref_cap',4096);self.carry=limits.get('carry_refs',True)
        if type(self.ref_cap) is not int or self.ref_cap<0:raise ValueError('invalid candidate reference cap')

    def syntax(self,v):
        start=time.process_time_ns()
        try:
            old=self.refs.get(id(v))
            if old is not None:
                # Private snapshots contain only strings/lists. Do not
                # allow altered wire data to stand behind a retained ref.
                if v is not old[0] or v['expanded']!=old[1] or v['surface']!=old[2]:raise ValueError('changed candidate syntax')
                self.store.candidate_hits+=1;return old[3:]
            self.store.candidate_seals+=1
            expanded,surface=wire(v['expanded']),wire(v['surface'])
            er=sr=None
            if self.carry:
                try:er=self.store.arena.intern(expanded);sr=self.store.arena.intern(surface)
                except I.ArenaFull:pass
            if self.carry and len(self.refs)<self.ref_cap:
                self.refs[id(v)]=(v,deepcopy(v['expanded']),deepcopy(v['surface']),expanded,surface,er,sr)
            return expanded,surface,er,sr
        finally:self.store.candidate_cpu_ns+=time.process_time_ns()-start

    def request_evidence(self,scope,kind,args,refs,role):
        if self.carry and all(x is not None for x in refs):return self.store.references(scope,kind,refs,role)
        return self.store.evaluate(scope,kind,args,role)

    def identity(self,v,depth,role):
        e,s,er,sr=self.syntax(v)
        try:dr=self.store.depth_ref(depth) if self.carry else None
        except I.ArenaFull:dr=None
        return self.request_evidence(self.scope,'request_identity',(e,depth),(er,dr),role)

    def prepared(self,v,depth,role):
        e,s,er,sr=self.syntax(v)
        try:dr=self.store.depth_ref(depth) if self.carry else None
        except I.ArenaFull:dr=None
        ident=self.request_evidence(self.scope,'request_identity',(e,depth),(er,dr),role)
        pure=self.request_evidence(self.scope,'primitive_program',(e,),(er,),role)
        typed=self.request_evidence(self.lane_id,'surface_program',(s,),(sr,),role)
        if pure.value!=typed.value:raise ValueError('surface expansion mismatch')
        return ident,pure,typed

class LaneReferenceEvidence(E.ReferenceEvidence):
    def __init__(self,limits):
        super().__init__(limits['evidence_cap'],limits.get('evidence_reuse',True),limits.get('arena_cap',32768))
        self.candidate_hits=0;self.candidate_seals=0;self.candidate_cpu_ns=0;self._depths={}
    def depth_ref(self,depth):
        if type(depth) is not int:raise ValueError('bad depth')
        if depth not in self._depths:self._depths[depth]=self.arena.intern(depth)
        return self._depths[depth]
    def report(self):
        return {**super().report(),'candidate_refs':dict(hits=self.candidate_hits,seals=self.candidate_seals,cpu_ns=self.candidate_cpu_ns)}

class StructuralCapabilities(S.EvidenceCapabilities):
    def __init__(self,limits,library):
        super().__init__(limits,library);self.store=LaneReferenceEvidence(limits)
    def lane(self,d,ins,continuation,spent):
        # Same V150 authorization, commitment, and result checks. Only the
        # lane representation differs at its opening boundary.
        if continuation is None and not ins:
            i=Q.digest(d);cmd=self.grants.get(i)
            if cmd is not None and cmd[0]=='search' and type(cmd[1]) is int and 1<=cmd[1]<=self.limits['quantum']:
                co=self.cohort(d)
                continuation=StructuralLane(L.contexts(co,self.limits),self.registry(dict(d[Q.OPTIONS])['arm']),self.limits,self.store,co,i)
        return super().lane(d,ins,continuation,spent)

class StructuralPopulation(S.SharedLanePopulation):
    def __init__(self,cs,arms,limits,library,mode,policy,fallback_name):
        L.LanePopulation.__init__(self,cs,arms,limits,library,mode,capability_type=StructuralCapabilities)
        self.policy=policy;self.name=policy['name'] or fallback_name;self.query=N.named_query(self.name) if self.name is not None else None
        self.active=policy['view']=='leading' and policy['name'] is not None
        self.window=limits['fusion_window'];self.fusions=[];self.calls=[];self.gates=[]
        if type(policy['min_prefix']) is not int or not 3<=policy['min_prefix']<=self.window:raise ValueError('invalid economic floor')

"""V150 optional lane integration with shared exact pure-work evidence.

The named query and literal relation guard remain independent. The mutable
task-population proof records are checked afresh against current requests.
Only pure typed-program construction and exact descriptor IDs are reused.
"""
import json,time
from . import work_evidence as W, lane_tasks as L,lane_task_fusion as F,task_population as Q,task_names as N,terms as T,reasoning as R,compose_agenda as A,symbolic_control as M

class EvidenceLane(L.RetainedLane):
    def __init__(self,cs,reg,limits,store,cohort,lane_id):
        super().__init__(cs,reg,limits)
        if L.sources(cs)!=cohort:raise ValueError('foreign evidence context')
        self.store=store;self.co=cohort;self.scope=Q.digest(cohort);self.lane_id=lane_id;self.current_id=None
        c=cs[0]
        def identity(expanded,depth):
            d=L.proof_descriptor(cohort,R.decode(expanded),depth);return (d,Q.digest(d))
        store.bind(self.scope,'request_identity',cohort,identity)
        store.bind(self.scope,'primitive_program',cohort,lambda expanded:A.canonical(A.distill(c,R.decode(expanded))))
        binding=(cohort,tuple(sorted(reg.names.items())),tuple(sorted(c.root_types.items())))
        store.bind(lane_id,'surface_program',binding,lambda surface:A.canonical(reg.program(c,R.decode(surface))))
    def identity(self,v,depth,role):
        return self.store.evaluate(self.scope,'request_identity',(Q.freeze(v['expanded']),depth),role)
    def prepared(self,v,depth,role):
        """Check independently obtained typed surface and primitive program.
        Keys bind exact expanded/surface data and fixed environment."""
        ident=self.identity(v,depth,role)
        pure=self.store.evaluate(self.scope,'primitive_program',(Q.freeze(v['expanded']),),role)
        typed=self.store.evaluate(self.lane_id,'surface_program',(Q.freeze(v['surface']),),role)
        if pure.value!=typed.value:raise ValueError('surface expansion mismatch')
        return ident,pure,typed
    def finish(self):
        super().finish();self.current_id=None
    def next_candidate(self,cohort,depth):
        if cohort!=self.co:raise ValueError('foreign lane cohort')
        if self.pos>=len(self.candidates) or not M.better(M.score(self.candidates[self.pos]),M.score(self.best)):
            self.finish();return
        ident,_,_=self.prepared(self.candidates[self.pos],depth+1,'head')
        self.request,self.current_id=ident.value;self.phase='checking'
    def consume(self,result,new,cohort,depth):
        if self.phase!='checking' or cohort!=self.co:raise ValueError('no pending transport')
        v=self.candidates[self.pos];ident,pure,_=self.prepared(v,depth+1,'consume')
        if ident.value!=(self.request,self.current_id) or json.loads(pure.value)!=result['program'] or len(result['checks'])!=len(self.cs):
            raise ValueError('foreign proof')
        self.checked_probes+=int(new)
        if all('certificate' in x for x in result['checks']):self.best=v;self.finish();return
        self.pos+=1;self.next_candidate(cohort,depth)

class EvidenceCapabilities(L.LaneCapabilities):
    def __init__(self,limits,library):
        super().__init__(limits,library)
        self.store=W.WorkEvidence(limits['evidence_cap'],limits.get('evidence_reuse',True))
    def lane(self,d,ins,continuation,spent):
        if ins:raise ValueError('lane cannot have completed dependencies')
        i=Q.digest(d);co=self.cohort(d);cmd=self.grants.pop(i,None)
        if cmd is None:raise ValueError('lane requires a bounded grant')
        l=continuation
        if l is None:
            if cmd[0]!='search':raise ValueError('unopened lane')
            l=EvidenceLane(L.contexts(co,self.limits),self.registry(dict(d[Q.OPTIONS])['arm']),self.limits,self.store,co,i)
        if cmd[0]=='search':
            if type(cmd[1]) is not int or not 1<=cmd[1]<=self.limits['quantum']:raise ValueError('invalid quantum')
            l.search(cmd[1],co,d[Q.DEPTH])
        elif cmd[0]=='proof':
            pid,new=cmd[1:];r=self.pop.records[pid]
            if pid!=l.current_id or r.spec!=l.request or r.status!='done' or r.spec[Q.KIND]!='transport':raise ValueError('unmatched transport task')
            l.consume(r.result,new,co,d[Q.DEPTH])
        elif cmd[0]=='cached_prefix':
            prefix=cmd[1]
            if not prefix or l.phase!='checking' or len(prefix)>len(l.candidates)-l.pos:raise ValueError('invalid prefix')
            # Independently rebind every current row and exact negative
            # proof record BEFORE mutation. Cached pure work is not a
            # cached claim about status, eligibility, or rejection.
            for j,pid in enumerate(prefix):
                v=l.candidates[l.pos+j]
                if not M.better(M.score(v),M.score(l.best)):raise ValueError('nonimproving prefix')
                ident,pure,typed=l.prepared(v,d[Q.DEPTH]+1,'commit')
                d2,k=ident.value;r=self.pop.records[pid]
                if (j==0 and (d2,k)!=(l.request,l.current_id)) or k!=pid or r.spec!=d2 or not F.negative(r) or json.loads(pure.value)!=r.result['program'] or len(r.result['checks'])!=len(l.cs) or all('certificate' in x for x in r.result['checks']):
                    raise ValueError('prefix contains unverified or positive proof')
            for pid in prefix:l.consume(self.pop.records[pid].result,False,co,d[Q.DEPTH])
        else:raise ValueError('bad grant')
        return Q.Step('pending' if l.available or l.phase=='checking' else 'done',1,l,
                      result=l.last if l.phase=='ready' else None,public=l.public())

class SharedLanePopulation(L.LanePopulation):
    def __init__(self,cs,arms,limits,library,mode,policy,fallback_name):
        super().__init__(cs,arms,limits,library,mode,capability_type=EvidenceCapabilities)
        self.policy=policy;self.name=policy['name'] or fallback_name;self.query=N.named_query(self.name) if self.name is not None else None
        self.active=policy['view']=='leading' and policy['name'] is not None
        self.window=limits['fusion_window'];self.fusions=[];self.calls=[];self.gates=[]
        if type(policy['min_prefix']) is not int or not 3<=policy['min_prefix']<=self.window:raise ValueError('invalid economic floor')
    def activate(self,policy):
        """Install a newly checked query only between complete slices.
        Retained lane, proof store and work evidence stay in place."""
        if any(r[Q.PUBLIC] is not None and r[Q.PUBLIC][L.PHASE]!='ready' for r in self.rows()):raise ValueError('unfinished slice')
        if policy['min_prefix']!=self.policy['min_prefix'] or policy['view']!='leading' or policy['name'] is None:raise ValueError('invalid activation policy')
        q=N.named_query(policy['name'])
        self.policy=policy;self.name=policy['name'];self.query=q;self.active=True
    def try_fuse(self,index,l):
        pid=l.current_id;r=self.pop.records.get(pid)
        if r is None or not F.negative(r):return False
        if r.spec!=l.request:raise ValueError('foreign first proof record')
        if not self.active:
            self.gates.append(dict(lane=index,admit=False,reason='acquisition_forecast'));return False
        floor=self.policy['min_prefix'];n=0
        for v in l.candidates[l.pos:l.pos+floor]:
            if not M.better(M.score(v),M.score(l.best)):break
            d,k=l.identity(v,1,'probe').value;r=self.pop.records.get(k)
            if r is None or r.spec!=d or not F.negative(r):break
            n+=1
        if n<floor:
            self.gates.append(dict(lane=index,admit=False,reason='local_transition_floor',probe=n));return False
        self.gates.append(dict(lane=index,admit=True,reason='estimated_positive',probe=n))
        start=l.pos;window=[]
        for j,v in enumerate(l.candidates[start:start+self.window]):
            if not M.better(M.score(v),M.score(l.best)):break
            ident,_,_=l.prepared(v,1,'window');window.append((j,ident.value[1]))
        known=tuple((i,r.public[1]) for i,r in self.pop.records.items() if r.spec[Q.KIND]=='transport' and r.status=='done')
        d=Q.descriptor('term',self.query,env={'_requests':tuple(window),'_known':known,'_flag':False})
        t=self.pop.submit(d)
        if self.pop.records[t].status=='pending':self.pop.step(t)
        r=self.pop.records[t];prefix=tuple(sorted(r.public)) if r.status=='done' and type(r.public) is frozenset else ()
        available=dict(known);literal=[]
        for row in window:
            if available.get(row[1]) is not False:break
            literal.append(row)
        ok=prefix==tuple(literal) and bool(prefix)
        self.calls.append(dict(task=t,lane=index,window=len(window),proposed=len(prefix),expected=len(literal),accepted=ok))
        if not ok:return False
        # Capture ledger delta before dispatch; append only after exact
        # independent whole-grant validation and integration succeeded.
        delta=[]
        for j,pid in prefix:
            record=self.pop.records[pid];v=l.candidates[start+j];p=record.result['program']
            delta.append((p['name'],record.result,dict(lane=index,task=pid,new=False,program=p['name'],surface=v['surface'],expanded=v['expanded'])))
        self.dispatch(self.ids[index],('cached_prefix',tuple(p for _,p in prefix)))
        for name,result,request in delta:self.checked[name]=result;self.proof_requests.append(request)
        self.fusions.append(dict(task=t,lane=index,count=len(prefix),proofs=[p for _,p in prefix]))
        return True

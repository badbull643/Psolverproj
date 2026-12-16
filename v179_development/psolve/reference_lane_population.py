"""Opt-in real V152 lane runtime using the generic reference population."""
from . import structural_task_evidence as H, lane_tasks as L, task_names as N, reference_population as P, task_population as Q, symbolic_control as M, reasoning as R

class Capabilities(H.StructuralCapabilities):
    def request_identity(self,d):return self.pop.identity(d)

class Population(H.StructuralPopulation):
    def __init__(self,cs,arms,limits,library,mode,policy,fallback_name):
        c=Capabilities(limits,library)
        p=P.ReferencePopulation(c.handlers(),limits['max_objects'],limits['max_depth'],limits['max_steps'],
            object_cap=limits.get('task_object_cap',32768),alias_cap=limits.get('task_alias_cap',32768),
            wire_cap=limits.get('task_wire_cap',4194304),share_rows=limits.get('task_share_rows',True),
            cache_validation=limits.get('task_cache_validation',True))
        c.pop=p
        L.LanePopulation.__init__(self,cs,arms,limits,library,mode,shared=(c,p))
        self.policy=policy;self.name=policy['name'] or fallback_name;self.query=N.named_query(self.name) if self.name is not None else None
        self.active=policy['view']=='leading' and policy['name'] is not None
        self.window=limits['fusion_window'];self.fusions=[];self.calls=[];self.gates=[]
        self.use_templates=limits.get("task_templates",False);self._templates={}
        if type(policy['min_prefix']) is not int or not 3<=policy['min_prefix']<=self.window:raise ValueError('invalid economic floor')

    def _bound_descriptor(self,key,goal,env,options=()):
        if not self.use_templates:return Q.descriptor('term',goal(),env=env,options=options)
        key=Q.freeze(R.encode(key))
        if key not in self._templates and len(self._templates)<8:
            self._templates[key]=self.pop.template('term',goal(),options=options)
        t=self._templates.get(key)
        return self.pop.bind(t,env) if t is not None else Q.descriptor('term',goal(),env=env,options=options)

    def decision(self,force):
        if not self.use_templates:return super().decision(force)
        rows=self.rows()
        if any(r[Q.PUBLIC] is not None and r[Q.PUBLIC][L.PHASE]!='ready' for r in rows):raise ValueError('unfinished slice')
        key=('allocation',len(self.ids),tuple(sorted(self.limits['pause_policy'].items())),self.mode!='adaptive',force)
        d=self._bound_descriptor(key,lambda:L.allocation_query(len(self.ids),self.limits['pause_policy'],self.mode!='adaptive',force),
            {'_lanes':rows,'_history':tuple(self.history)})
        i=self.pop.submit(d)
        if self.pop.records[i].status=='pending':self.pop.step(i)
        v,spent,stale,have,projected=self.pop.records[i].public
        if spent!=self.spent:raise ValueError('symbolic spent mismatch')
        selected=None if v is None else v[-1]
        self.decisions.append(dict(task=i,rows=R.encode(tuple(sorted(projected))),spent=spent,stale=stale,have_best=have,force=force,
                                   value=R.encode(v),selected=selected))
        return selected

    def rows(self):return self.pop.project(self.ids)
    def one_slice(self,index,n):
        i=self.ids[index];before=self.pop.records[i].spent
        self.dispatch(i,('search',n))
        l=self.pop.records[i].continuation
        while l.phase=='checking':
            if self.try_fuse(index,l):continue
            request=l.request;pid=self.pop.identity(request);new=pid not in self.pop.records
            # Ordinary term task emits the current proof obligation(s)
            # from the live lane relation. No provider-specific proof task
            # generation in the population dispatcher.
            d=self._bound_descriptor(('obligation',),L.obligation_query,{'_lanes':self.rows()},{'emit':True})
            e=self.pop.submit(d)
            if self.pop.records[e].status=='pending':self.pop.step(e)
            if self.pop.records[e].status!='done' or pid not in self.pop.records:raise ValueError('proof emission failed')
            r=self.pop.records[pid]
            if r.spec!=request:raise ValueError('foreign proof descriptor')
            if r.status=='pending':self.pop.step(pid)
            p=r.result['program'];self.checked[p['name']]=r.result
            candidate=l.candidates[l.pos]
            self.proof_requests.append(dict(lane=index,task=pid,new=new,program=p['name'],surface=candidate['surface'],expanded=candidate['expanded']))
            self.dispatch(i,('proof',pid,new))
        s=l.last;self.spent+=s['consumed'];improve=M.better(M.score(s['best']),M.score(self.best))
        if improve:self.best=s['best']
        self.history.append((len(self.history),index,improve));self.steps.append(dict(arm=self.arms[index],state=s,total=self.spent))
        return s

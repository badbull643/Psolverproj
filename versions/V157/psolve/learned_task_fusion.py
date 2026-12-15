"""Execute a discovered ordinary named query on actual task relations.
The learned query proposes; an independent exact cached-negative guard
is authoritative. Mismatch falls back to atomic task processing.
"""
from . import task_names as N,lane_tasks as L,lane_task_fusion as F,task_population as Q,terms as T,reasoning as R,compose_agenda as A,symbolic_control as M

class LearnedLanePopulation(F.FusedLanePopulation):
    def __init__(self,cs,arms,limits,library,mode,name):
        super().__init__(cs,arms,limits,library,mode)
        self.name=name;self.query=N.named_query(name);self.calls=[]
    def try_fuse(self,index,l):
        pid=Q.digest(l.request)
        if pid not in self.pop.records or not F.negative(self.pop.records[pid]):return False
        start=l.pos;window=[]
        for j,v in enumerate(l.candidates[start:start+self.window]):
            if not M.better(M.score(v),M.score(l.best)):break
            z=R.decode(v['expanded']);p=l.reg.program(l.cs[0],R.decode(v['surface']))
            if p!=A.distill(l.cs[0],z):raise ValueError('surface mismatch')
            d=L.proof_descriptor(self.co,z,1);window.append((j,Q.digest(d)))
        known=tuple((i,r.public[1]) for i,r in self.pop.records.items() if r.spec[Q.KIND]=='transport' and r.status=='done')
        d=Q.descriptor('term',self.query,env={'_requests':tuple(window),'_known':known,'_flag':False})
        t=self.pop.submit(d)
        if self.pop.records[t].status=='pending':self.pop.step(t)
        r=self.pop.records[t];prefix=tuple(sorted(r.public)) if r.status=='done' and type(r.public) is frozenset else ()
        literal=[];available=dict(known)
        for row in window:
            if available.get(row[1]) is not False:break
            literal.append(row)
        ok=prefix==tuple(literal) and bool(prefix)
        self.calls.append(dict(task=t,lane=index,window=len(window),proposed=len(prefix),expected=len(literal),accepted=ok))
        if not ok:return False
        for j,pid in prefix:
            record=self.pop.records[pid];v=l.candidates[start+j];p=record.result['program'];self.checked[p['name']]=record.result
            self.proof_requests.append(dict(lane=index,task=pid,new=False,program=p['name'],surface=v['surface'],expanded=v['expanded']))
        self.dispatch(self.ids[index],('cached_prefix',tuple(p for _,p in prefix)))
        self.fusions.append(dict(task=t,lane=index,count=len(prefix),proofs=[p for _,p in prefix]))
        return True

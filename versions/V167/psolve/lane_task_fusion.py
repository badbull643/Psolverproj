"""Optional relational fusion of a prefix of already rejected requests.

Pure request selection uses normal finite T quantifiers. The dispatch
adapter only consumes completed exact negative proof outcomes. No
change to search ordering, proof admission or candidate scores.
"""
from . import lane_tasks as L,task_population as Q,terms as T,reasoning as R,compose_agenda as A,symbolic_control as M

def rejected_prefix_query():
    x,y=map(T.var,('_request','_outcome'))
    d=T.param('_requests');known=T.param('_known')
    rejected=T.exists(y,known,(y[0]==x[1])&~y[1])
    first=T.minimum(x,d,x[0],~rejected)
    return T.setof(x,d,rejected&T.if_(first==None,True,x[0]<first))

def negative(record):
    return record.status=='done' and record.spec[Q.KIND]=='transport' and record.public[0]=='transport' and record.public[1] is False

class FusionCapabilities(L.LaneCapabilities):
    def lane(self,d,ins,continuation,spent):
        i=Q.digest(d);cmd=self.grants.get(i)
        if cmd is None or cmd[0]!='cached_prefix':return super().lane(d,ins,continuation,spent)
        self.grants.pop(i)
        l=continuation;co=self.cohort(d);prefix=cmd[1]
        if not prefix or l is None or ins:raise ValueError('invalid prefix')
        # Validate the WHOLE grant against immutable requests and negative
        # records before mutating the continuation. Reuse exact old typed
        # expansion check; no new candidate result is inferred.
        for j,pid in enumerate(prefix):
            v=l.candidates[l.pos+j]
            if not M.better(M.score(v),M.score(l.best)):raise ValueError('nonimproving prefix')
            z=R.decode(v['expanded']);p=l.reg.program(l.cs[0],R.decode(v['surface']))
            if p!=A.distill(l.cs[0],z):raise ValueError('surface mismatch')
            d2=L.proof_descriptor(co,z,d[Q.DEPTH]+1);r=self.pop.records[pid]
            if pid!=Q.digest(d2) or r.spec!=d2 or not negative(r) or r.result['program']!=p or all('certificate' in x for x in r.result['checks']):
                raise ValueError('prefix contains unverified or positive proof')
        for pid in prefix:l.consume(self.pop.records[pid].result,False,co,d[Q.DEPTH])
        return Q.Step('pending' if l.available or l.phase=='checking' else 'done',1,l,
                      result=l.last if l.phase=='ready' else None,public=l.public())

class FusedLanePopulation(L.LanePopulation):
    def __init__(self,cs,arms,limits,library,mode):
        super().__init__(cs,arms,limits,library,mode,capability_type=FusionCapabilities)
        self.fusions=[];self.window=limits['fusion_window']
    def try_fuse(self,index,l):
        pid=Q.digest(l.request)
        # Avoid a meta-query when the first request is not cached negative.
        if pid not in self.pop.records or not negative(self.pop.records[pid]):return False
        start=l.pos;window=[]
        for j,v in enumerate(l.candidates[start:start+self.window]):
            if not M.better(M.score(v),M.score(l.best)):break
            z=R.decode(v['expanded']);p=l.reg.program(l.cs[0],R.decode(v['surface']))
            if p!=A.distill(l.cs[0],z):raise ValueError('surface mismatch')
            d=L.proof_descriptor(self.co,z,1);window.append((j,Q.digest(d)))
        known=tuple((i,r.public[1]) for i,r in self.pop.records.items()
                    if r.spec[Q.KIND]=='transport' and r.status=='done')
        q=rejected_prefix_query()
        d=Q.descriptor('term',q,env={'_requests':tuple(window),'_known':known})
        t=self.pop.submit(d)
        if self.pop.records[t].status=='pending':self.pop.step(t)
        prefix=tuple(sorted(self.pop.records[t].public));literal=[]
        available=dict(known)
        for row in window:
            if available.get(row[1]) is not False:break
            literal.append(row)
        if prefix!=tuple(literal) or not prefix:raise ValueError('prefix witness mismatch')
        for j,pid in prefix:
            record=self.pop.records[pid];v=l.candidates[start+j]
            p=record.result['program'];self.checked[p['name']]=record.result
            self.proof_requests.append(dict(lane=index,task=pid,new=False,program=p['name'],surface=v['surface'],expanded=v['expanded']))
        self.dispatch(self.ids[index],('cached_prefix',tuple(p for _,p in prefix)))
        self.fusions.append(dict(task=t,lane=index,count=len(prefix),proofs=[p for _,p in prefix]))
        return True

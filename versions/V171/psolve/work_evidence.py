"""V150: scoped exact pure-work evidence, separate from mutable task state.

Keys are portable request data, not semantic equivalence classes. Registered
operations are explicitly trusted pure computations over fixed scoped inputs.
A frozen record can be reused only for an identical request in that scope.
CPU ledgers are descriptive; counters do not depend on measured time.
"""
from dataclasses import dataclass
from collections import defaultdict
import time
from . import task_population as Q, reasoning as R, terms as T

@dataclass(frozen=True)
class Evidence:
    request:tuple
    identity:str
    value:object
    def row(self):
        return (self.identity,*self.request,self.value)

class WorkEvidence:
    def __init__(self,cap=4096,reuse=True):
        if type(cap) is not int or cap<0:raise ValueError('invalid evidence cap')
        self.cap=cap;self.reuse=reuse;self._ops={};self._records={};self._identities={};self.counts=defaultdict(lambda:dict(hits=0,computations=0,unretained=0));self.roles=defaultdict(int);self.cpu=defaultdict(int)
    def bind(self,scope,kind,binding,operation):
        """A binding identifies the fixed environment; equivalent rebinds
        reuse the same original implementation, not a replacement routine."""
        if type(scope) is not str or type(kind) is not str:raise ValueError('nonportable scope or operation')
        key=(scope,kind);hash(binding);wire=Q.freeze(R.encode(binding))
        if key in self._ops:
            if self._ops[key][0]!=wire:raise ValueError('foreign evidence scope')
        else:self._ops[key]=(wire,operation)
    def evaluate(self,scope,kind,args,role):
        if type(args) is not tuple:raise ValueError('nonportable evidence args')
        if type(scope) is not str or type(kind) is not str:raise ValueError('nonportable scope or operation')
        start=time.process_time_ns();request=(scope,kind,args)
        # Python equalities (True == 1, Fraction(1) == 1) are broader
        # than exact portable structural identity; index the typed wire.
        hash(args);key=(scope,kind,Q.freeze(R.encode(args)));count=self.counts[kind];self.roles[(role,kind)]+=1
        prior=self._records.get(key)
        if prior is not None and self.reuse:
            count['hits']+=1;self.cpu[kind]+=time.process_time_ns()-start;return prior
        _,op=self._ops[(scope,kind)]
        value=op(*args);hash(value);R.encode(value)
        count['computations']+=1
        # Recomputing ablation pays for identical values, never a second
        # logical operation. A different output is a purity error.
        if prior is not None:
            if not R.same(prior.value,value):raise ValueError('nonrepeatable evidence operation')
            result=prior
        else:
            identity=Q.digest(request)
            if identity in self._identities and self._identities[identity]!=key:raise ValueError('evidence identity collision')
            result=Evidence(request,identity,value)
            if len(self._records)<self.cap:
                self._records[key]=result;self._identities[identity]=key
            else:count['unretained']+=1
        self.cpu[kind]+=time.process_time_ns()-start
        return result
    def snapshot(self):
        return tuple(x.row() for x in self._records.values())
    def report(self):
        return dict(cap=self.cap,retained=len(self._records),reuse=self.reuse,counts=dict(sorted(self.counts.items())),
                    roles=[(r,k,n) for (r,k),n in sorted(self.roles.items())],cpu_ns=dict(self.cpu),
                    snapshot_digest=Q.digest(self.snapshot()))
    def cost_rows(self):
        # Actual measured elementary requests, projected as portable rows.
        return tuple((k,v['computations'],v['hits'],v['unretained']) for k,v in sorted(self.counts.items()))

def work_query():
    """Ordinary T cost summary; counts are not a claim about CPU."""
    rows=T.param('_work');r=T.var('_record')
    return T.wrap((T.total(r,rows,r[1]),T.total(r,rows,r[2]),T.total(r,rows,r[3])))

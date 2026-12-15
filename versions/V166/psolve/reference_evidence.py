"""Pure work keyed by checked structural references, with portable export."""
import time
from . import work_evidence as W, structural_identity as I, task_population as Q, reasoning as R

class ReferenceEvidence(W.WorkEvidence):
    def __init__(self,cap=4096,reuse=True,arena_cap=32768):
        super().__init__(cap,reuse);self.arena=I.Arena(arena_cap)

    def evaluate(self,scope,kind,args,role):
        if type(args) is not tuple:raise ValueError('nonportable evidence args')
        if type(scope) is not str or type(kind) is not str:raise ValueError('nonportable scope or operation')
        try:refs=tuple(self.arena.intern(x) for x in args)
        except (I.ArenaFull,TypeError):
            # The fallback uses the same portable identity ledger. Some
            # portable types (e.g. a Fraction subclass) may encode just
            # like an admitted local type: bridge only on exact wire
            # equality, not digest equality or broad Python equality.
            start=time.process_time_ns();hash(args)
            key=(scope,kind,Q.freeze(R.encode(args)))
            return self._evaluate_key(scope,kind,args,key,role,start)
        return self.references(scope,kind,refs,role)

    def references(self,scope,kind,refs,role):
        if type(scope) is not str or type(kind) is not str or type(refs) is not tuple:raise ValueError('bad evidence request')
        start=time.process_time_ns()
        args=tuple(self.arena.resolve(x) for x in refs)
        key=(scope,kind,tuple(x.slot for x in refs))
        return self._evaluate_key(scope,kind,args,key,role,start)

    def _evaluate_key(self,scope,kind,args,key,role,start):
        count=self.counts[kind];self.roles[(role,kind)]+=1
        prior=self._records.get(key);identity=None
        if prior is None:
            request=(scope,kind,args);identity=Q.digest(request)
            previous=self._identities.get(identity)
            if previous is not None:
                prior=self._records[previous]
                if not R.same(prior.request,request):raise ValueError('evidence identity collision')
                # No additional record or alias allocation. A rare bridge
                # pays portable verification; usual local hits never do.
        if prior is not None and self.reuse:
            count['hits']+=1;self.cpu[kind]+=time.process_time_ns()-start;return prior
        _,op=self._ops[(scope,kind)];value=op(*args);hash(value);R.encode(value);count['computations']+=1
        if prior is not None:
            if not R.same(prior.value,value):raise ValueError('nonrepeatable evidence operation')
            result=prior
        else:
            result=W.Evidence(request,identity,value)
            if len(self._records)<self.cap:self._records[key]=result;self._identities[identity]=key
            else:count['unretained']+=1
        self.cpu[kind]+=time.process_time_ns()-start
        return result

    def report(self):
        return {**super().report(),'arena':self.arena.report()}

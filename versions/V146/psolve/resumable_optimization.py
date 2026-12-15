"""Retain the actual existing generic maximum-search frontier across budgets."""
from collections import defaultdict
import heapq,time,copy
from . import projection as P, compose_agenda as A, reasoning as R, terms as T

class MaximumSession:
    def __init__(self,n,edges,restarts=32,seed=0):
        edges=tuple(edges)
        if type(n) is not int or not 0<=n<=P.MAX_GROUND or any(type(e) is not int or not 0<e<(1<<n) for e in edges):
            raise ValueError('invalid finite conflict family')
        if type(restarts) is not int or not 1<=restarts<=256:raise ValueError('invalid restarts')
        self.n=n;self.edges=edges;self.best=P._greedy(n,edges,restarts,seed)
        self.seen={(1<<n)-1};self.serial=0;self.heap=[];self.degree=defaultdict(int)
        self.nodes=0;self.pops=0;self.greedy_calls=1;self.stop=None
        for e in edges:
            for b in P.bits(e):self.degree[b]+=1
        self._offer((1<<n)-1,edges)
    def _offer(self,mask,active):
        if not active:
            if mask.bit_count()>self.best.bit_count():self.best=mask
            return
        u=P._upper(mask,active)
        if u>self.best.bit_count():
            self.serial+=1;heapq.heappush(self.heap,(-u,-mask.bit_count(),self.serial,mask,active))
    def snapshot(self):
        upper=max(self.best.bit_count(),-self.heap[0][0] if self.heap else 0)
        return dict(best_mask=self.best,relaxation_lower=self.best.bit_count(),upper=upper,
                    expanded=self.nodes,seen=len(self.seen),open_nodes=len(self.heap),
                    proved_relaxation=upper==self.best.bit_count())
    def advance(self,node_cap,deadline_ns=None):
        if type(node_cap) is not int or not max(1,self.nodes)<=node_cap<=P.MAX_NODES:
            raise ValueError('invalid cumulative allowance')
        self.stop='node_cutoff'
        while self.heap and self.nodes<node_cap:
            if deadline_ns is not None and time.monotonic_ns()>=deadline_ns:
                self.stop='wall_cutoff';break
            nu,_,_,mask,active=heapq.heappop(self.heap);self.pops+=1
            if -nu<=self.best.bit_count():continue
            self.nodes+=1
            e=min(active,key=lambda e:(e.bit_count(),-sum(self.degree[x] for x in P.bits(e)),e))
            for b in sorted(P.bits(e),key=lambda b:(-self.degree[b],b)):
                child=mask^b
                if child in self.seen:continue
                self.seen.add(child);self._offer(child,tuple(f for f in active if not f&b))
        if not self.heap:self.stop='exhausted'
        return self.snapshot()

class VerifiedMaximumSession:
    """Only the existing unrestricted cardinality max/min transport shapes.
    Replays the certificate once, and checks each incumbent in the original.
    No resume claim for counting, general objectives or other quantifiers.
    """
    def __init__(self,cert,restarts=32,seed=0):
        cert=copy.deepcopy(cert)
        A.verify(cert)
        c=A.context(R.decode(cert['source']),cert['parameters'])
        self.ctx=c;self.cert=cert;self.t=t=c.source;self.p=p=c.parameters;self.S=S=t.args[0]
        ty=tuple(cert['signature']);k=t.args[1].args[1]
        if not (k.op=='const' and k.args[0] is None):raise P.Unsupported('restricted cardinality')
        if ty==('forall','exists',False) and c.mode=='universal' and t.op=='maximum' and R.same(t.args[2],T.card(S)):
            self.complement=False
            ground=T.fast(c.shape.ground)(p)
            self.g=tuple(sorted(ground,key=lambda x:A.C.canonical(R.encode(x)))) if isinstance(ground,(set,frozenset)) else tuple(ground)
        elif ty==('forall','exists',True) and t.op=='minimum' and R.same(t.args[2],T.card(S)):
            self.complement=True;self.g=tuple(T.fast(c.ground)(p))
        else:raise P.Unsupported('unsupported resumable objective')
        ix={v:i for i,v in enumerate(self.g)}
        masks=tuple(sorted((sum(1<<ix[v] for v in row) for row in R.decode(cert['candidate_rows'])),key=lambda v:(v.bit_count(),v)))
        self.session=None
        if 0 in masks:
            if not self.complement:raise P.Unsupported('empty conflict')
        else:self.session=MaximumSession(len(self.g),masks,restarts,seed)
        self.pred=T.fast(t.args[-1]);self.witness_checks=0
    def advance(self,node_cap,deadline_ns=None):
        if type(node_cap) is not int or not 1<=node_cap<=P.MAX_NODES:raise ValueError('invalid allowance')
        if self.session is None:
            return dict(status='infeasible_checked',lower=None,upper=None,witness=R.encode(None),search=None,transport='complement')
        q=self.session.advance(node_cap,deadline_ns)
        w=frozenset(v for i,v in enumerate(self.g) if bool(q['best_mask']&(1<<i))!=self.complement)
        if not self.pred(dict(self.p,**{self.S.args[0]:w})):raise ValueError('witness violates original')
        self.witness_checks+=1
        lo,hi=(len(self.g)-q['upper'],len(w)) if self.complement else (len(w),q['upper'])
        out=dict(status='exact' if lo==hi else 'bounded_unresolved',lower=lo,upper=hi,witness=R.encode(w),search=q)
        if self.complement:out['transport']='complement'
        return out

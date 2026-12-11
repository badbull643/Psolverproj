"""Lazy exact sparse support search, Boolean invariant residuals. No full dictionary build."""
from engine import maps,reverse_features,endpoint,verify,bits,mul
from itertools import combinations
from collections import Counter
import time
GOAL=(-1,0)
class Limit(Exception):pass
class Oracle:
    def __init__(self,t,cap=2000000):
        self.t=t;self.F=maps(t);self.rows={};self.cols={};self.work=Counter();self.cap=cap
    def charge(self,key,n=1):
        self.work[key]+=n
    def col(self,m):
        if m not in self.cols:
            s=set()
            for j,F in enumerate(self.F):
                p={0}
                for i in bits(m):
                    self.charge('column_product_pairs',len(p)*len(F[i]));
                    p=mul(p,F[i])
                s.update((j,q) for q in p^{m})
            if endpoint(self.t,m):s.add(GOAL)
            self.cols[m]=frozenset(s);self.charge('columns');self.charge('column_entries',len(s))
        return self.cols[m]
    def row(self,r):
        if r not in self.rows:
            if r==GOAL:
                t=self.t;out=set()
                for x in [t['start'],t['target']]:
                    for k in range(1,min(t['degree'],x.bit_count())+1):
                        for b in combinations(list(bits(x)),k):
                            m=sum(1<<i for i in b);self.charge('endpoint_candidates')
                            if m in out:out.remove(m)
                            else:out.add(m)
            else:
                out,n,p=reverse_features(self.t,self.F,*r);self.charge('reverse_candidates',n);self.charge('reverse_product_pairs',p)
            self.rows[r]=frozenset(out);self.charge('rows');self.charge('row_entries',len(out))
        return self.rows[r]
    def check(self):
        if sum(self.work.values())>self.cap:raise Limit('work cap')

def solve(t,k=16,node_cap=5000,work_cap=2000000,seed=(),policy='small-row'):
    if policy not in ("small-row","first-row","deferred-goal"):raise ValueError("unknown policy")
    if k<0 or len(set(seed))>k or any(type(m)!=int or not 0<m<1<<t["n"] or m.bit_count()>t["degree"] for m in seed):raise ValueError("invalid support bound or seed")
    start=time.perf_counter_ns();O=Oracle(t,work_cap);dead={};nodes=0;answer=None;proof=None
    def visit(S,R):
        nonlocal nodes
        if S in dead:return False
        if nodes>=node_cap:raise Limit('node cap')
        nodes+=1
        if not R:
            return sorted(S)
        if len(S)>=k:
            dead[S]=('bound',None,());return False
        # All residual rows are exact; any odd row needs an additional constituent.
        if policy=='deferred-goal' and R=={GOAL}:
            # Enumerate the symmetric difference of endpoint submonomials a degree at a time.
            # Each degree layer is sorted; never build an unvisited higher layer.
            children=[]
            for d in range(1,t["degree"]+1):
                layer=[]
                for x,y in [(t["start"],t["target"]),(t["target"],t["start"])]:
                    for b in combinations(list(bits(x)),d):
                        m=sum(1<<i for i in b);O.charge("endpoint_candidates");O.check()
                        if m not in S and m&y!=m:layer.append(m)
                O.charge("branch_candidates",len(layer));O.check()
                for m in sorted(layer):
                    children.append(m);C=O.col(m);O.charge("residual_update_entries",len(R)+len(C));O.check()
                    a=visit(S|{m},R^C)
                    if a:return a
            dead[S]=('row',GOAL,tuple(children));return False
        if policy=='first-row':
            row=min(R);support=O.row(row);O.charge("row_scan_entries",len(support));cand=support-S
        else:
            # Goal row is potentially wide. Inspect algebraic residuals first.
            best=None
            for r in sorted(R-({GOAL} if policy=="deferred-goal" else set()),key=lambda r:(r==GOAL,r)):
                support=O.row(r);O.charge("row_scan_entries",len(support));C=support-S; O.check()
                if best is None or (len(C),r)<(len(best[1]),best[0]):best=(r,C)
                if not C:break
                if len(C)==1:break
            row,cand=best
        O.check()
        # Try sparse features with useful endpoint parity first, then deterministic mask.
        O.charge("branch_candidates",len(cand));O.check()
        children=sorted(cand,key=lambda m:(not endpoint(t,m),m.bit_count(),m))
        for m in children:
            C=O.col(m);O.charge("residual_update_entries",len(R)+len(C));O.check()
            a=visit(S|{m},R^C)
            if a:return a
        dead[S]=('row',row,tuple(children));return False
    try:
        S=frozenset(seed);R={GOAL}
        for m in sorted(S):R^=O.col(m);O.check()
        answer=visit(S,frozenset(R))
        status='separated' if answer else 'excluded-within-bound'
        if answer and not verify(t,answer):raise AssertionError('invalid separator')
    except Limit as e:status='unknown';proof=str(e)
    return dict(status=status,certificate=answer or None,seed=list(seed),bound=k,nodes=nodes,work=dict(O.work),wall_ns=time.perf_counter_ns()-start,limit=proof,dead=[{'support':sorted(S),'kind':v[0],'row':v[1],'children':v[2]} for S,v in dead.items()] if status=='excluded-within-bound' else [])

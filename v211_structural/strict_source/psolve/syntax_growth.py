"""V178 cost-stratified grammar: persistent, demand-grown syntax, not semantics.

Recovered budget compositions and primitive signatures. Each call adds one
new structural candidate, advancing a serializable cost/operation/partition/
operand cursor. No candidate value or mathematical domain is read.
"""
from . import elementary as E, proof_rules as Q, base_objects as O
from .grammar_budget import comps
from .program_kernel import Invalid
from .residual_unified import Stop

class Growth:
    def __init__(self,a,m,root,max_cost,max_terms):
        self.a,self.m,self.root=a,m,root
        self.max_cost,self.max_terms=max_cost,max_terms
        self.layers=[[] for _ in range(max_cost+1)]
        self.pool=[];self.seen=set();self.k=1;self.op=0;self.split=0;self.pair=0;self.done=False
        self.ops=tuple(op for op,(ins,out) in E.SIGNATURES.items() if out=='N' and ins=='NN')
        for v in (0,1):self.admit(Q.const(a,v),0)
        for _,t in Q.sites(root):
            m.pay('syntax_seed_site')
            if t.op=='term/const':
                try:
                    if E.sort(Q.literal(a,t))=='N':self.admit(t,0)
                except Invalid:continue
    def admit(self,t,k):
        self.m.pay('syntax_candidate')
        if t in self.seen:return False
        if len(self.pool)>=self.max_terms:raise Stop('syntax term cap')
        self.seen.add(t);self.layers[k].append(t);self.pool.append(t)
        return True
    def next(self):
        a=self.a;m=self.m
        while not self.done:
            m.pay('grammar_cursor')
            if self.k>self.max_cost:self.done=True;return None
            if self.op>=len(self.ops):
                self.k+=1;self.op=self.split=self.pair=0;continue
            parts=tuple(comps(self.k-1,2))
            if self.split>=len(parts):
                self.op+=1;self.split=self.pair=0;continue
            i,j=parts[self.split];xs,ys=self.layers[i],self.layers[j]
            if self.pair>=len(xs)*len(ys):
                self.split+=1;self.pair=0;continue
            # divmod here addresses syntax-list storage, not a solver primitive.
            x,y=divmod(self.pair,len(ys));self.pair+=1
            t=a.call('term/'+self.ops[self.op],xs[x],ys[y])
            if self.admit(t,self.k):return t
        return None
    def get(self,i):
        while len(self.pool)<=i:
            t=self.next()
            if t is None:return None
        return self.pool[i]
    def snapshot(self):
        a=self.a
        return a.call('grammar/state',a.seq(*(a.seq(*q) for q in self.layers)),
                      a.datum((self.k,self.op,self.split,self.pair,self.done)))
    @classmethod
    def restore(cls,a,m,root,max_cost,max_terms,s):
        layers,cursor=O.need(s,'grammar/state',2)
        obj=cls.__new__(cls);obj.a,obj.m,obj.root=a,m,root
        obj.max_cost,obj.max_terms=max_cost,max_terms
        obj.layers=[list(x.args) for x in layers.args]
        if len(obj.layers)!=max_cost+1:raise Invalid('foreign grammar depth')
        obj.pool=[t for q in obj.layers for t in q];obj.seen=set(obj.pool)
        if len(obj.seen)!=len(obj.pool) or len(obj.pool)>max_terms:raise Invalid('foreign grammar pool')
        obj.k,obj.op,obj.split,obj.pair,obj.done=a.value(cursor)
        obj.ops=tuple(op for op,(ins,out) in E.SIGNATURES.items() if out=='N' and ins=='NN')
        return obj
    def stats(self):return tuple(len(q) for q in self.layers)

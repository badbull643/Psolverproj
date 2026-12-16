"""V178 typed, named syntax growth + V128 observed vector-hole abstraction.

No carrier iteration or mathematical value evaluation. Fair round-robin
over operation/partition branches, then progression by structural cost.
New definitions come only from distinct already checked local membership
proofs. A named call is transparently expanded into elementary syntax for
the existing checker; the generator itself does not evaluate that syntax.
"""
from collections import deque
from . import elementary as E, proof_rules as Q, base_objects as O, definition_growth as D
from .grammar_budget import comps
from .program_kernel import Invalid
from .residual_unified import Stop

class Growth:
    def __init__(self,a,m,root,max_cost,max_terms):
        self.a,self.m,self.root=a,m,root
        self.max_cost,self.max_terms=max_cost,max_terms
        self.layers=[[] for _ in range(max_cost+1)]
        self.pool=[];self.seen=set();self.k=1;self.jobs=deque();self.derived_jobs=deque();self.turn=0;self.done=False
        self.defs={};self.provenance=[];self.examples={};self.used={};self.origins={}
        self.ops={op:2 for op,(ins,out) in E.SIGNATURES.items() if out=='N' and ins=='NN'}
        self.events=[]
        for v in (0,1):self.admit(Q.const(a,v),0)
        for _,t in Q.sites(root):
            m.pay('syntax_seed_site')
            if t.op=='term/const':
                try:
                    if E.sort(Q.literal(a,t))=='N':self.admit(t,0)
                except Invalid:continue
        self.new_layer()
    def admit(self,t,k):
        self.m.pay('syntax_candidate')
        if t in self.seen:return False
        if len(self.pool)>=self.max_terms:raise Stop('syntax term cap')
        self.seen.add(t);self.layers[k].append(t);self.pool.append(t)
        return True
    def add_jobs(self,op):
        if self.k>self.max_cost:return
        for split in comps(self.k-1,self.ops[op]):
            self.m.pay('grammar_partition')
            if all(self.layers[i] for i in split):
                (self.derived_jobs if op in self.defs else self.jobs).append((op,split,0))
    def new_layer(self):
        for op in self.ops:self.add_jobs(op)
    def next(self):
        a=self.a;m=self.m
        while not self.done:
            m.pay('grammar_cursor')
            if self.k>self.max_cost:self.done=True;return None
            if not self.jobs and not self.derived_jobs:
                self.k+=1
                if self.k<=self.max_cost:self.new_layer()
                continue
            # Fairness across primitive and acquired grammar groups regardless
            # of the number of new definitions. Neither starves the other.
            use_derived=bool(self.derived_jobs) and (not self.jobs or self.turn==1)
            queue=self.derived_jobs if use_derived else self.jobs
            op,split,index=queue.popleft()
            self.turn=0 if use_derived else 1
            lists=tuple(self.layers[i] for i in split);n=1
            for xs in lists:n*=len(xs)
            if index>=n:continue
            if index+1<n:queue.append((op,split,index+1))
            addresses=[];q=index
            for xs in reversed(lists):
                q,r=divmod(q,len(xs));addresses.append(r)
            args=tuple(xs[i] for xs,i in zip(lists,reversed(addresses)))
            if op in self.defs:
                body=self.defs[op]['body']
                # V178 expansion cap is structural, independent of numeric values.
                if D.expanded_size(body,args,m)>D.MAX_EXPANSION:continue
                t=D.as_b(a,body,args)
            else:t=a.call('term/'+op,*args)
            if self.admit(t,self.k):
                if op in self.defs:
                    self.used[op]+=1
                    origin=a.call('grammar/invocation',a.symbol(op),a.seq(*args),t)
                    self.origins[t]=origin
                    self.events.append(dict(status='grammar_definition_invoked',definition=op,invocation=a.pack(origin),paid=m.paid))
                return t
        return None
    def get(self,i):
        while len(self.pool)<=i:
            t=self.next()
            if t is None:return None
        return self.pool[i]
    def observe(self,p):
        """Promote a structural definition from two complete checked examples.
        This is V178 exact typed naming/expansion, not a general theorem."""
        a=self.a;m=self.m
        goal,rule,payload,children=O.need(p,'proof/step',4)
        if goal.op!='term/member' or len(self.defs)>=24:return None
        t=goal.args[0]
        if t.op=='term/const':return None
        try:
            shape=D.syntactic_shape(t,m)
            if sum(1 for _ in Q.sites(t))<5:return None
            key=a.datum(shape)
            old=self.examples.get(key)
            if old is None:
                if len(self.examples)<96:self.examples[key]=p
                return None
            prior=O.need(old,'proof/step',4)[0].args[0]
            if prior is t:return None
            body,vectors=D.generalize((prior,t),m)
            if D.cost(body)<2 or not vectors or D.count_nodes(body)>D.MAX_BODY:return None
            types=('N',)*len(vectors);out=D.infer(body,types,{})
            if out!='N':raise Invalid('definition sort')
            name=D.name_of(types,out,body)
            if name in self.defs:return None
            flat=D.expanded(body,{})
            for i,source in enumerate((prior,t)):
                args=tuple(v[i] for v in vectors)
                if D.as_b(a,flat,args) is not source:raise Invalid('source expansion mismatch')
            # No concrete numeric atom is copied into a supplied definition.
            origin=a.call('definition/grammar-origin',a.symbol(name),a.datum(body),a.atom(len(types)),old,p)
            self.defs[name]=dict(inputs=types,output=out,body=flat)
            self.provenance.append(origin);self.ops[name]=len(types);self.used[name]=0
            self.add_jobs(name)
            return origin
        except Invalid:return None
    def inherit(self,other):
        """Carry only acquired syntax definitions from the same live session.
        New task literal seeds, candidate layers and search state stay fresh."""
        if other.a is not self.a or self.defs or self.provenance:raise Invalid('foreign grammar transfer')
        self.provenance=list(other.provenance);self.examples=dict(other.examples)
        self.defs={k:dict(v) for k,v in other.defs.items()}
        for name,item in self.defs.items():
            self.ops[name]=len(item['inputs']);self.used[name]=0
            self.add_jobs(name)
    def snapshot(self):
        a=self.a
        return a.call('grammar/state',a.seq(*(a.seq(*q) for q in self.layers)),
                      a.datum((self.k,tuple(self.jobs),tuple(self.derived_jobs),self.turn,self.done)),
                      a.seq(*self.provenance),a.seq(*(a.seq(k,p) for k,p in self.examples.items())),
                      a.datum(self.used),a.seq(*self.origins.values()))
    @classmethod
    def restore(cls,a,m,root,max_cost,max_terms,s):
        layers,cursor,prov,examples,used,origins=O.need(s,'grammar/state',6)
        obj=cls.__new__(cls);obj.a,obj.m,obj.root=a,m,root
        obj.max_cost,obj.max_terms=max_cost,max_terms
        obj.layers=[list(x.args) for x in layers.args]
        if len(obj.layers)!=max_cost+1:raise Invalid('foreign grammar depth')
        obj.pool=[t for q in obj.layers for t in q];obj.seen=set(obj.pool)
        if len(obj.seen)!=len(obj.pool) or len(obj.pool)>max_terms:raise Invalid('foreign grammar pool')
        obj.k,jobs,derived,obj.turn,obj.done=a.value(cursor);obj.jobs=deque(jobs);obj.derived_jobs=deque(derived)
        obj.provenance=list(prov.args);obj.examples={q.args[0]:q.args[1] for q in examples.args}
        obj.used=a.value(used);obj.origins={q.args[2]:q for q in origins.args};obj.events=[]
        obj.ops={op:2 for op,(ins,out) in E.SIGNATURES.items() if out=='N' and ins=='NN'};obj.defs={}
        for q in obj.provenance:
            name,b,n,p0,p1=O.need(q,'definition/grammar-origin',5)
            name=name.atom;body=a.value(b);types=('N',)*n.atom
            if D.infer(body,types,{})!='N' or D.name_of(types,'N',body)!=name or name in obj.defs:raise Invalid('foreign grammar definition')
            obj.defs[name]=dict(inputs=types,output='N',body=D.expanded(body,{}));obj.ops[name]=len(types)
        if set(obj.used)!=set(obj.defs) or any(op not in obj.ops or len(split)!=obj.ops[op] for op,split,i in (*obj.jobs,*obj.derived_jobs)):raise Invalid('foreign grammar branch')
        return obj
    def stats(self):return tuple(len(q) for q in self.layers)

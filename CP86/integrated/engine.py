"""One bounded B program synthesizer for observations and its own search traces."""
import sys
from pathlib import Path
from collections import Counter, defaultdict
from heapq import heappop, heappush

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0,str(ROOT/'CP85/full_engine'))
from psolve.base_objects import Arena

OPS = ('add','sub','mul','lt')
LIMIT = 2**128


def goal(a, inputs, outputs):
    xs = tuple(map(tuple,inputs))
    ys = tuple(outputs)
    if not xs or not xs[0] or len(xs)!=len(ys) or any(len(x)!=len(xs[0]) for x in xs):
        raise ValueError('expected nonempty rectangular examples')
    if any(type(x) is not int or abs(x)>=LIMIT for row in (*xs,ys) for x in row):
        raise ValueError('bounded integers required')
    return a.call('goal',a.datum(xs),a.datum(ys))


def apply(op,x,y):
    if op=='add': z=x+y
    elif op=='sub': z=x-y
    elif op=='mul': z=x*y
    elif op=='lt': z=int(x<y)
    else: raise ValueError('unknown operation')
    if abs(z)>=LIMIT:
        raise OverflowError
    return z


def run(p,args):
    if p.op=='arg':
        i, = p.args
        if type(i.atom) is not int or not 0<=i.atom<len(args):
            raise ValueError('operand')
        return args[i.atom]
    if p.kind=='atom' and type(p.atom) is int and p.atom in (0,1):
        return p.atom
    if p.op not in OPS:
        raise ValueError('unknown operation')
    x,y=p.args
    return apply(p.op,run(x,args),run(y,args))


def size(p):
    return 1+sum(map(size,p.args)) if p.op in OPS else 0


def walk(p):
    if p.op in OPS:
        yield p
        for q in p.args:
            yield from walk(q)


def template(a,p):
    """Lift distinct argument leaves to shared ports, retaining constants."""
    names = {}
    def lift(x):
        if x.op=='arg':
            return a.call('arg',a.atom(names.setdefault(x,len(names))))
        if x.op in OPS:
            return a.call(x.op,*map(lift,x.args))
        return x
    shape=lift(p)
    return shape,len(names)


def bind(a,p,args):
    if p.op=='arg':
        return args[p.args[0].atom]
    if p.op in OPS:
        return a.call(p.op,*(bind(a,v,args) for v in p.args))
    return p


def acquire(a,successes):
    origins=defaultdict(set)
    for task,p in successes:
        for part in walk(p):
            if 2<=size(part)<=5:
                shape,arity=template(a,part)
                if 1<=arity<=2:
                    origins[shape,arity].add(task)
    ranked=sorted(origins,key=lambda k:(-len(origins[k]),size(k[0])))
    return a.seq(*(a.call('rule',shape,a.atom(n),a.seq(*sorted(origins[shape,n],
                 key=lambda t:t.ref.slot))) for shape,n in ranked[:6]))


def conflict(values, ys):
    """An equal observation with different outputs refutes standalone sufficiency."""
    seen={}
    for i,x in enumerate(values):
        k=seen.setdefault(x,i)
        if ys[k]!=ys[i]:
            return k,i
    return None


def features(values,ys,cost,depth,witness):
    return (sum(x==y for x,y in zip(values,ys)),len(set(values)),
            int(witness is None),-cost,-depth)


class Search:
    def __init__(self,a,task,library,priority,mode,cap):
        if mode not in ('fifo','shared','plain') or type(cap) is not int or cap<1:
            raise ValueError('configuration')
        self.a,self.task,self.library,self.priority=a,task,library,priority
        self.mode,self.cap=mode,cap
        if task.op!='goal' or len(task.args)!=2:
            raise ValueError('expected a goal')
        self.xs,self.ys=map(a.value,task.args)
        self.count=Counter()
        self.bank={}
        self.nodes=[]
        self.queues=[[],[]]
        self.done=set()
        self.answer=None
        self.best=(-1,None)
        self.spent=0
        self.trace=[]
        self.rule_size=size(priority)
        self.macros=[(p,n.atom,size(p)) for p,n,_ in (r.args for r in library.args)]
        self.first_witness=None

    def pay(self,c):
        if self.spent+c>self.cap:
            raise StopIteration
        self.spent+=c

    def put(self,v,p,cost,depth,origin,from_rule):
        if v in self.bank:
            return
        if v==self.ys:
            self.answer=p
            self.best=(len(v),p)
            self.count['mixed_solution']=int(origin==3)
            self.count['reused_solution']=int(from_rule)
            return
        bad=conflict(v,self.ys)
        f=features(v,self.ys,cost,depth,bad)
        if f[0]>self.best[0]:
            self.best=(f[0],p)
        rank=0
        if self.mode!='fifo':
            self.pay(1+self.rule_size)
            try:
                rank=run(self.priority,f)
            except OverflowError:
                rank=0
        idx=len(self.nodes)
        self.bank[v]=idx
        self.nodes.append((v,p,cost,depth,origin,from_rule,bad,f))
        heappush(self.queues[0],(0,idx))
        heappush(self.queues[1],(-rank,idx))

    def propose(self,i,j,lane):
        x,u,c,d,m,s,_,_=self.nodes[i]
        y,v,e,h,n,t,_,_=self.nodes[j]
        provenance=m|n|(1<<lane)
        for op in OPS:
            if i>j and op in ('add','mul'):
                continue
            self.pay(1)
            try:
                result=tuple(apply(op,b,z) for b,z in zip(x,y))
            except OverflowError:
                continue
            if result not in self.bank:
                self.put(result,self.a.call(op,u,v),1+c+e,1+max(d,h),provenance,s or t)
                if self.answer is not None:
                    return
        for shape,arity,charge in self.macros:
            if arity==1 and i!=j:
                continue
            self.pay(charge)
            self.count['macro_attempts']+=1
            try:
                result=tuple(run(shape,(b,z)) for b,z in zip(x,y))
            except OverflowError:
                continue
            if result not in self.bank:
                p=bind(self.a,shape,(u,v))
                self.count['new_from_macro']+=1
                self.put(result,p,size(p),charge+max(d,h),provenance,True)
                if self.answer is not None:
                    return

    def expand(self,idx,lane):
        node=self.nodes[idx]
        bad=node[6]
        # One explicit subgoal: find an operand separating the collision.
        order=list(range(len(self.nodes)))
        if lane and self.mode=='shared' and bad is not None:
            i,j=bad
            self.count['requested']+=1
            self.pay(1)
            for k in order:
                if (idx,k) in self.done:
                    continue
                self.pay(1)
                w=self.nodes[k][0]
                if w[i]!=w[j]:
                    self.count['resolved']+=1
                    if any((idx,h) not in self.done for h in range(k)):
                        self.count['redirected']+=1
                    if self.first_witness is None:
                        self.first_witness=self.a.call('contrast',node[1],self.a.atom(i),
                                                      self.a.atom(j),self.nodes[k][1])
                    order.remove(k)
                    order.insert(0,k)
                    break
        learner=getattr(self,'learner',None)
        if learner is not None:
            perm,handle=learner.menu([self.nodes[k][1] for k in order[:64]])
            order=[order[i] for i in perm]+order[64:]
        for pos,k in enumerate(order):
            before=self.spent
            for x,y in ([(idx,k)] if idx==k else [(idx,k),(k,idx)]):
                if (x,y) in self.done:
                    continue
                self.done.add((x,y))
                try:
                    self.propose(x,y,lane)
                except StopIteration:
                    if learner is not None and pos<len(perm):
                        learner.attempt(handle,perm[pos],False,self.spent-before)
                    raise
                if self.answer is not None:
                    if learner is not None and pos<len(perm):
                        learner.attempt(handle,perm[pos],True,self.spent-before)
                    return
            if learner is not None and pos<len(perm) and self.spent>before:
                learner.attempt(handle,perm[pos],False,self.spent-before)

    def solve(self):
        bad=conflict(self.xs,self.ys)
        if bad is not None:
            self.count['indistinguishable']=1
            self.first_witness=self.a.call('collision',*map(self.a.atom,bad))
            return None
        try:
            for j,v in enumerate(zip(*self.xs)):
                self.put(v,self.a.call('arg',self.a.atom(j)),0,0,0,False)
                if self.answer is not None:
                    return self.answer
            for c in (0,1):
                self.put((c,)*len(self.ys),self.a.atom(c),0,0,0,False)
                if self.answer is not None:
                    return self.answer
            claimed=set()
            while True:
                lane=len(claimed)%2 if self.mode!='fifo' else 0
                q=self.queues[lane]
                while q and q[0][1] in claimed:
                    heappop(q)
                if not q:
                    break
                idx=heappop(q)[1]
                claimed.add(idx)
                self.trace.append((lane,idx))
                self.expand(idx,lane)
                if self.answer is not None:
                    break
        except StopIteration:
            pass
        return self.answer

    def receipt(self):
        return self.a.call('receipt',self.task,self.priority,self.library,
                           self.a.atom(self.mode),self.a.atom(self.cap),self.a.atom(self.spent),
                           self.a.datum(dict(self.count)),self.first_witness or self.a.atom(None),
                           self.answer or self.a.atom(None))

    def reflections(self):
        """Turn used intermediate terms and nearby unused ones into a new task."""
        if self.answer is None:
            return []
        used=set(walk(self.answer))
        out=[]
        for idx,(_,p,*_,f) in enumerate(self.nodes):
            if p not in used:
                continue
            for row in self.nodes[idx+1:idx+9]:
                if row[1] not in used and row[-1]!=f:
                    out.extend([(f,1),(row[-1],0)])
                    break
        return out

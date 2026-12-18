"""CP85. One small expression VM and a search over its programs.

No campaign, sequence family, recurrence solver or pretrained program is
imported. During search a tuple is the working syntax of a B datum.
"""
from itertools import product
from functools import lru_cache
from collections import Counter
from . import base_objects as B

OPS=('+','-','*','%','//','==','<')
N,J,A=('n',),('j',),('a',)
ONE=('int',1)
ZERO=('int',0)


def arithmetic(op,x,y):
    if op=='+': return x+y
    if op=='-': return x-y
    if op=='*': return x*y
    if op=='%': return x%y
    if op=='//': return x//y
    if op=='==': return int(x==y)
    if op=='<': return int(x<y)
    raise ValueError(op)


def evaluate(p,n,out,parents,j=0,acc=0):
    op,*args=p
    if op=='int': return args[0]
    if op=='n': return n
    if op=='j': return j
    if op=='a': return acc
    if op=='read':
        k=evaluate(args[1],n,out,parents,j,acc)
        data=out if args[0]==-1 else parents[args[0]]
        return data[k] if 0<=k<len(data) else 0
    if op=='loop':
        init,body=args
        value=evaluate(init,n,out,parents)
        for k in range(n+1):
            value=evaluate(body,n,out,parents,k,value)
            if value.bit_length()>4096: raise OverflowError
        return value
    return arithmetic(op,*(evaluate(x,n,out,parents,j,acc) for x in args))


def sources(p):
    if p[0]=='read' and p[1]>=0: yield p[1]
    for q in p[1:]:
        if isinstance(q,tuple): yield from sources(q)


def run(model,library,count,cache=None):
    seed,p=model
    cache={} if cache is None else cache
    parents={}
    for k in set(sources(p)):
        if k not in cache: cache[k]=run(library[k],library,count,cache)
        parents[k]=cache[k]
    out=list(seed)
    while len(out)<count:
        v=evaluate(p,len(out),out,parents)
        if v.bit_length()>4096: raise OverflowError
        out.append(v)
    return tuple(out[:count])


def wire(x):
    a=B.Arena()
    return a.pack(a.datum(x))


def restore(w):
    a=B.Arena()
    return a.value(a.unpack(w))


def cross(left,right,ops):
    for x,y in product(left,right):
        for op in ops:
            if op in ('+','*','==') and x>y and left is right: continue
            yield (op,x,y)


def address_space():
    """Close index registers under two layers of affine arithmetic.
    Retain one spelling of each address on a small synthetic grid."""
    atoms=[N,J,ONE]
    cells=[(n,j) for n in range(6) for j in range(n+1)]
    seen={}
    for _ in range(2):
        for p in atoms+list(cross(atoms,atoms,('+','-'))):
            v=tuple(evaluate(p,n,[],{},j) for n,j in cells)
            if any(0<=x<=n for x,(n,j) in zip(v,cells)):
                seen.setdefault(v,p)
        atoms=list(seen.values())
    return [p for p in seen.values() if all(0<=evaluate(p,n,[],{},j)<n
            for n in range(3,10) for j in range(n))]


def contains(p,x):
    return p==x or any(contains(q,x) for q in p[1:] if isinstance(q,tuple))


ADDRESSES=address_space()
SCALARS=[N,ZERO,ONE,('int',2),('int',3),('int',4)]
GRID=[J,N,ONE,ZERO,('+',J,ONE),('+',N,ONE)]
# These products are search spaces. No test for a mathematical family.
BASE=('point','iterate','grow','join','predicate','expand')


def reads(source,local):
    return [('read',source,p) for p in ADDRESSES if contains(p,J)==local]


def loops(terms):
    for term in terms:
        for init in (ZERO,ONE):
            for op in ('+','*','-'):
                yield ('loop',init,(op,A,term))


def generate(name,parents):
    basic=SCALARS+reads(-1,False)
    if name=='point':
        yield from basic
        yield from cross(basic,basic,OPS)
    elif name=='grow':
        for p in cross(basic,basic,OPS[:3]):
            yield from cross([p],basic,OPS[:5])
    elif name=='iterate':
        yield from loops(GRID)
        yield from loops(cross(GRID,GRID,OPS))
    elif name=='predicate':
        for test in cross(GRID,GRID,OPS[:5]):
            for flag in cross([test],GRID,OPS[5:]):
                yield from loops(cross([flag],GRID,('*',)))
    elif name=='join':
        # Same operation for every pair of array reads, including two
        # unrelated sources. No special role for the current sequence.
        fields=[p for i in range(-1,parents) for p in reads(i,True)]
        yield from loops(cross(fields,fields,OPS[:3]))
    elif name=='expand':
        for p in cross(basic,basic,OPS[:3]):
            for q in cross([p],basic,OPS[:3]):
                yield from cross([q],SCALARS,OPS[:5])
    else: raise ValueError(name)


def unify(x,y):
    """Anti-unify two program trees, retaining repeated variable constraints."""
    holes={}
    def visit(a,b):
        if a==b: return a
        if isinstance(a,tuple) and isinstance(b,tuple) and a[0]==b[0] and a[0] not in ('int','read'):
            return (a[0],*(visit(i,j) for i,j in zip(a[1:],b[1:],strict=True)))
        return ('hole',holes.setdefault((a,b),len(holes)))
    skeleton=visit(x,y)
    return skeleton,tuple(holes)


def fill(p,args):
    if p[0]=='hole': return args[p[1]]
    return (p[0],*(fill(q,args) if isinstance(q,tuple) else q for q in p[1:]))


def domain(pair):
    x,y=pair
    if x[0]==y[0]=='int': return [('int',j) for j in range(-3,10)]
    if x[0]==y[0]=='read': return reads(-1,contains(x,J))
    return list(dict.fromkeys([x,y,*SCALARS,*reads(-1,False)]))


def induction(previous,p):
    for other in previous:
        template,holes=unify(other,p)
        if template[0]=='hole' or not 1<=len(holes)<=2: continue
        if all(fill(template,[pair[j] for pair in holes])==goal
               for j,goal in enumerate((other,p))):
            yield ('vary',template,holes)


def leaves(p):
    if p[0] in ('int','read','n','j'): yield p
    elif p!=A:
        for q in p[1:]: yield from leaves(q)


def replace(p,path,q):
    if not path: return q
    k=path[0]
    return p[:k]+(replace(p[k],path[1:],q),)+p[k+1:]


def paths(p,prefix=()):
    if p[0] in ('int','read','n','j'): yield prefix
    elif p!=A:
        for i,q in enumerate(p[1:],1):
            yield from paths(q,prefix+(i,))


def selectors(x,y,path=()):
    if x==y: return
    if x[0]!=y[0] or x[0] in ('int','read'):
        yield path
    else:
        for i,(p,q) in enumerate(zip(x[1:],y[1:]),1):
            yield from selectors(p,q,path+(i,))


def proposals(plan,parents):
    op=plan[0]
    if op=='generate': yield from generate(plan[1],parents)
    elif op=='vary':
        for values in product(*(domain(h) for h in plan[2])):
            yield fill(plan[1],values)
    elif op=='copy': yield plan[1]
    elif op=='rewrite':
        _,expr,sites=plan
        atoms=list(dict.fromkeys(leaves(expr)))
        for path in sites:
            for q in cross(atoms,atoms,OPS[:3]):
                yield replace(expr,path,q)
    elif op=='splice':
        # Abstract one occurrence of any subprogram, including another
        # learned splice's product. Share its application at new sites.
        _,expr,positions=plan
        for path in positions:
            sub=expr
            for j in path: sub=sub[j]
            for q in cross([sub],[sub,*SCALARS],OPS[:5]):
                yield replace(expr,path,q)
    elif op=='slice':
        from itertools import islice
        yield from islice(proposals(plan[1],parents),plan[2],plan[3])
    elif op=='chain':
        for child in plan[1:]: yield from proposals(child,parents)
    else: raise ValueError(op)


@lru_cache(maxsize=220000)
def closed(p,n):
    """Cache only expressions independent of data and of the source bank."""
    return evaluate(p,n,(),{})


def pure(p):
    return p[0]!='read' and all(pure(q) for q in p[1:] if isinstance(q,tuple))


def trial(data,bank,plan,limit,blocked=()):
    """Return a model, candidate count and matched generator. The first
    three observations are seeds. Verify every remaining value in order."""
    n0=3
    parents={i:run(x,bank,len(data)) for i,x in enumerate(bank)}
    work=0
    for job in plan[1:]:
        if job[0]=='generate' and job[1] in blocked: continue
        for p in proposals(job,len(bank)):
            if work>=limit: return None,work,None
            work+=1
            try:
                fixed=pure(p)
                def value(i):
                    return closed(p,i) if fixed else evaluate(p,i,data[:i],parents)
                # Invert generic output coordinates with exact integer targets.
                x=value(n0)
                candidates=[q for q in (ONE,N,('+',N,ONE),('-',N,ONE))
                            if x==evaluate(q,n0,(),{})*data[n0]]
                for i in range(n0+1,len(data)):
                    if not candidates: break
                    x=value(i)
                    candidates=[q for q in candidates if x==evaluate(q,i,(),{})*data[i]]
                if candidates:
                    q=p if candidates[0]==ONE else ('//',p,candidates[0])
                    model=(data[:n0],q)
                    if run(model,bank,len(data))==data:
                        return model,work,job
            except (OverflowError,ZeroDivisionError): pass
    return None,work,None


def objective(data):
    """Candidate research priorities derived only from observations."""
    return (len(set(data)),sum(x==0 for x in data),
            sum(x.bit_length() for x in data),
            sum(x>y for x,y in zip(data,data[1:])),
            len(set(y-x for x,y in zip(data,data[1:]))))


def policies(history):
    """Synthesize a signed feature preference from earlier cost differences."""
    if len(history)<2: return ('min',0,0)
    score=Counter()
    for i,(x,cost) in enumerate(history):
        for y,other in history[:i]:
            for j,(u,v) in enumerate(zip(x,y)):
                score[j]+=((u>v)-(u<v))*((cost>other)-(cost<other))
    j=max(score,key=lambda z:abs(score[z]),default=0)
    return ('min',j,(score[j]>0)-(score[j]<0))


class Research:
    def __init__(self):
        self.bank=[]
        self.plan=('chain',*(('generate',k) for k in BASE))
        self.pending=[]
        self.events=[]
        self.history=[]
        self.changes=[]
        self.cost=0
        self.repairs=[]

    def save(self):
        return wire((tuple(self.bank),self.plan,tuple(self.pending),tuple(self.events),
                     tuple(self.history),tuple(self.changes),self.cost,tuple(self.repairs)))

    @classmethod
    def load(cls,w):
        s=cls()
        bank,s.plan,pending,events,history,changes,s.cost,repairs=restore(w)
        s.repairs=list(repairs)
        s.bank,s.pending,s.events,s.history,s.changes=map(list,(bank,pending,events,history,changes))
        return s

    def add(self,rows):
        for row in rows:
            row=tuple(row)
            if len(row)<8 or any(type(v)!=int for v in row): raise ValueError('expected integer prefix')
            self.pending.append((row,0,-1))

    def revise(self,p,job):
        # A mutation can move a generator, bind a new exemplar, or introduce a
        # parameterized generator. It competes on prior search traces.
        old=self.plan[1:]
        priority=[('copy',p)]
        prior=[q[1] for q in old if q[0]=='copy']
        priority+=list(induction(prior,p))[:4]
        # Learn which sites in a generator to expand. Transfer earlier
        # selectors to new trees when the selected positions still exist.
        sites=list(paths(p))
        learned=[k for rule in old if rule[0]=='rewrite' for k in rule[2]]
        learned+=[k for other in prior for k in selectors(p,other)]
        selected=tuple(dict.fromkeys(k for k in learned if k in sites))
        if selected: priority.append(('rewrite',p,selected[:3]))
        if job[0]=='generate': priority.append(job)
        elif job[0]=='vary': priority.insert(0,job)
        return ('chain',*dict.fromkeys(priority+list(old)))

    def repair(self,limit=10000):
        """On a plateau, compose a new generator from successful trees.
        Retain it only when it solves a previously open prefix."""
        if not self.pending or not self.bank: return False
        if self.repairs and self.repairs[-1][0]==(len(self.bank),len(self.events)):
            return False
        modules=[]
        for _,p in reversed(self.bank):
            sites=tuple(dict.fromkeys(path[:j] for path in paths(p)
                                     for j in range(len(path),-1,-1)))
            modules.append(('splice',p,sites))
        proposed=('chain',*dict.fromkeys(modules))
        for idx,(data,attempt,_) in enumerate(self.pending):
            model,work,job=trial(data,self.bank,proposed,limit)
            self.cost+=work
            self.repairs.append(((len(self.bank),len(self.events)),data,work,job))
            if model:
                self.plan=('chain',*dict.fromkeys((job,*self.plan[1:])))
                # The normal learner will recheck the new generator and
                # apply the same acceptance test to subsequent changes.
                self.pending[idx]=(data,attempt,-1)
                return True
        return False

    def step(self,limit=90000,mutate=True):
        eligible=[(i,z) for i,z in enumerate(self.pending) if z[2]<len(self.bank)]
        if not eligible: return self.repair() if mutate else False
        goal=policies(self.history) if mutate else ('min',0,0)
        idx,(data,attempt,_) = min(eligible,key=lambda z:(
            z[1][1],goal[2]*objective(z[1][0])[goal[1]],z[0]))
        self.pending.pop(idx)
        version=len(self.bank)
        model,work,job=trial(data,self.bank,self.plan,limit)
        self.cost+=work
        self.history.append((objective(data),work if model else limit+1))
        self.events.append((data,attempt,version,goal,work,job))
        if model is None:
            self.pending.append((data,attempt+1,version))
            return True
        if mutate:
            candidate=self.revise(model[1],job)
            # Shadow execution on previous observations. Accept only if
            # prior coverage survives and the combined score improves.
            oldtotal=newtotal=0
            examples=[data]+[z[0] for z in self.events[:-1] if z[-1] is not None][-3:]
            keep=True
            for sample in examples:
                old,c,_=trial(sample,self.bank,self.plan,1500)
                new,d,_=trial(sample,self.bank,candidate,1500)
                self.cost+=c+d
                oldtotal+=c if old else 1501
                newtotal+=d if new else 1501
                if old and not new: keep=False
            adopt=keep and newtotal<oldtotal
            self.changes.append((version,job,oldtotal,newtotal,adopt,candidate))
            if adopt: self.plan=candidate
        self.bank.append(model)
        return True

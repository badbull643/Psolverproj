"""V189 typed transformation programs: closed term -> denotation -> scalar.

Composition is explicit in certificates. Checker reconstructs each
instruction's input from its parent and validates the local contract;
it never reruns the proposal scheduler, join search or active-set search.
"""
import itertools,math,collections
from fractions import Fraction
from . import mission as M,reasoning as R,terms as T,transform_core as C,residual_unified as U,program_kernel as K
from . import denotation as N,relation_program as G,statistic_program as S,state_transform as D,lazy_reduce as L,lazy_symbolic as Z

KINDS=('count','exists','forall','total','minimum','maximum')
def exact(v):return type(v) in (int,bool,Fraction)
def task(t,p):return M.normalize(dict(schema=M.SCHEMA,kind='evaluate',parameters=p,term=R.encode(t)))
def scalar(t,p,m):
    m.pay('closed_scalar_instruction');o,a=t.op,t.args
    if o=='const':return a[0]
    if o=='param':return p[a[0]]
    if o=='if':return scalar(a[1] if scalar(a[0],p,m) else a[2],p,m)
    if o=='and':return bool(scalar(a[0],p,m)) and bool(scalar(a[1],p,m))
    if o=='or':return bool(scalar(a[0],p,m)) or bool(scalar(a[1],p,m))
    if o=='index':return scalar(a[0],p,m)[scalar(a[1],p,m)]
    if o in T.BINDERS or o.startswith('dom_') or o=='var':raise U.Unsupported('not closed scalar')
    return K.fn(o,[scalar(z,p,m) for z in a])
def ground(dom,p,m):
    o,a=dom.op,dom.args
    if o=='dom_integers':
        lo,hi=[N.integer(scalar(z,p,m)) for z in a];return range(lo,hi+1)
    if o=='dom_tuples':
        ds=[ground(z,p,m) for z in a];n=math.prod(len(x) for x in ds)
        m.pay('ground_row',n);return tuple(itertools.product(*ds))
    if o=='const' and isinstance(a[0],(tuple,frozenset)):return tuple(a[0])
    raise U.Unsupported('not ground aggregate carrier')
def dependent(t):
    if t.op not in KINDS:return False
    q,dom,*body=t.args;v=q.args[0]
    return any(x.op in T.BINDERS and v in T.free_vars(x.args[1]) for z in body for x in T.walk(z))

def component_goals(goal):
    """Exact product partition by factor scopes (not sample correlation)."""
    e=goal.e;fs=goal.factors();parent={v:v for v in goal.live}
    def root(v):
        while parent[v]!=v:v=parent[v]
        return v
    for role,i in fs:
        ds=sorted(e.deps[i]);e.m.pay('component_scope',len(ds)+1)
        for v in ds[1:]:parent[root(v)]=root(ds[0])
    groups=collections.defaultdict(list)
    for v in goal.live:groups[root(v)].append(v)
    vs=sorted(tuple(a) for a in groups.values())
    if len(vs)<2:return []
    out=[]
    for k,g in enumerate(vs):
        a=[(r,i) for r,i in fs if e.deps[i]<=set(g) and (e.deps[i] or k==0)]
        c=e.op('and',*(i for r,i in a if r=='guard'))
        s=e.op('add',*(i for r,i in a if r=='score')) if goal.s is not None else None
        w=[i for r,i in a if r=='mass'];kind='exists' if goal.kind=='forall' else goal.kind
        out.append(N.Goal(e,c,s,kind,g,w))
    return out

def combine(kind,vals):
    if kind=='count':return math.prod(vals)
    if kind=='exists':return all(vals)
    if kind=='forall':return not all(vals)
    if kind in ('minimum','maximum'):return sum(vals)
    # Each pair is (mass, score sum), product measure with additive score.
    mass,total=1,0
    for m,s in vals:mass,total=mass*m,total*m+s*mass
    return total

class Interpreter:
    def __init__(self,m,library=None):
        self.m=m;self.library=library or [];self.stats=collections.Counter();self.observations=[]
    def closed(self,t,p,program=None):
        self.m.pay('proof_instruction');o=t.op
        if program is not None:
            op=program['op']
            if op=='scalar':
                v=scalar(t,p,self.m)
                if not exact(v):raise K.Invalid('nonexact scalar')
                return v,program
            if op=='logic':
                return self.logic(t,p,program)
            if op=='aggregate':return self.aggregate(t,p,program)
            if op=='lower':
                g=N.Goal.lower(task(t,p),self.m);v,_=self.finite(g,program['body']);return v,program
            if op=='hyper':
                from . import hyper_program as H
                h=H.Ground(t,p,self.m);mask,edges,_=h.generate(program['grounding']);v=H.verify(mask,edges,h.w,program['proof'],self.m);return v,program
            if op=='chart':
                from . import affine_chart as A
                v=A.Chart(task(t,p),self.m).verify_chart(program['proof']);return v,program
            raise K.Invalid('unknown closed instruction')
        if o not in KINDS:
            if not any(z.op in T.BINDERS for z in T.walk(t)):
                v=scalar(t,p,self.m)
                if not exact(v):raise U.Unsupported('nonexact scalar')
                return v,{'op':'scalar'}
            return self.logic(t,p)
        from . import hyper_program as H
        # Universal subset grounding can create a new hyperedge denotation.
        if H.eligible(t):
            h=H.Ground(t,p,self.m);mask,edges,grounding=h.generate();search=H.Search(h.n,h.w,self.m);pr=search.proof(mask,edges);self.stats.update(search.stats);self.stats['ground_edges']+=len(edges)
            return H.weight(pr['witness'],h.w),{'op':'hyper','grounding':grounding,'proof':pr}
        if dependent(t):return self.aggregate(t,p)
        real=any(x.op=='dom_reals' for x in T.walk(t.args[1]))
        if real:
            from . import affine_chart as A
            v,pr=A.Chart(task(t,p),self.m).search_chart();self.stats['chart']+=1
            return v,{'op':'chart','proof':pr}
        g=N.Goal.lower(task(t,p),self.m);v,pr=self.finite(g);return v,{'op':'lower','body':pr}
    def logic(self,t,p,program=None):
        o=t.op;a=t.args
        if o not in ('and','or','not','if','eq','ne','le','lt','add','mul','sub','neg','mod','floordiv','div','pow','abs'):raise U.Unsupported('unsupported composed scalar')
        cs=[];vs=[];given=program['children'] if program is not None else None
        def child(ix):
            if given is not None and len(cs)>=len(given):raise K.Invalid('missing scalar child')
            v,pr=self.closed(a[ix],p,given[len(cs)] if given is not None else None);cs.append(pr);return v
        x=child(0)
        if o=='if':v=child(1 if x else 2)
        elif o=='and':v=bool(x) and bool(child(1))
        elif o=='or':v=bool(x) or bool(child(1))
        else:v=K.fn(o,[x]+[child(i) for i in range(1,len(a))])
        if given is not None and len(given)!=len(cs):raise K.Invalid('unused scalar child')
        if not exact(v):raise U.Unsupported('nonexact scalar')
        return v,{'op':'logic','children':cs}
    def aggregate(self,t,p,program=None):
        if t.op not in KINDS:raise K.Invalid('not aggregate')
        q,dom,*body=t.args;o=t.op;name=q.args[0];ds=ground(dom,p,self.m)
        if len(ds)>self.m.cap-self.m.paid:raise U.Unsupported('outer aggregate budget')
        order=list(ds);self.m.pay('outer_carrier',len(order))
        scores={}
        if o in ('minimum','maximum','total'):
            for x in order:
                z=scalar(T.substitute(body[0],name,x),p,self.m)
                if not exact(z):raise U.Unsupported('nonexact outer score')
                scores[Z.Expr.literal_key(x)]=z
            if o in ('minimum','maximum'):order.sort(key=lambda x:scores[Z.Expr.literal_key(x)],reverse=o=='maximum')
        cs=[];total=0;done=False;given=program['children'] if program is not None else None
        for x in order:
            if given is not None and len(cs)>=len(given):raise K.Invalid('incomplete aggregate cover')
            self.m.pay('aggregate_row');cond=T.substitute(body[-1],name,x)
            v,pr=self.closed(cond,p,given[len(cs)] if given is not None else None);cs.append(pr)
            if o=='count':total+=bool(v)
            elif o=='total' and v:total+=scores[Z.Expr.literal_key(x)]
            elif o=='minimum' or o=='maximum':
                if v:total=scores[Z.Expr.literal_key(x)];done=True;break
            elif o=='exists' and v:total=True;done=True;break
            elif o=='forall' and not v:total=False;done=True;break
        if given is not None and len(given)!=len(cs):raise K.Invalid('unused aggregate child')
        if o in ('minimum','maximum') and not done:raise U.Unsupported('empty optimum')
        if o in ('exists','forall') and not done:total=o=='forall'
        self.stats['aggregate_rows']+=len(cs)
        return total,{'op':'aggregate','children':cs}
    def statistic(self,g,program=None):
        if g.weights or g.live!=tuple(range(len(g.e.slots))):raise U.Unsupported('statistic needs unweighted full carrier')
        compiler=S.Compile(g.e);p=compiler.build(g.c,g.s,g.kind);self.stats['table_reuse']+=compiler.hits
        if program is not None:
            mode=program['mode']
            if mode=='dual':
                if g.kind not in ('count','total','exists','forall') or not S.dual(p,program['terms'],self.m):raise K.Invalid('invalid dual')
                return (g.kind=='forall' if g.kind in ('exists','forall') else 0),program
            if mode=='witness':
                if g.kind not in ('exists','forall'):raise K.Invalid('witness aggregate')
                S.check_witness(p,program['values'],self.m);return g.kind=='exists',program
            if mode!='recurrence':raise K.Invalid('unknown statistic instruction')
            machine=S.Machine(p,self.m,program['order']);v,stats=machine.run();self.stats.update({k:z for k,z in stats.items() if isinstance(z,int)});return v,program
        if g.kind in ('count','total','exists','forall') and p['counters']:
            d=S.discover_dual(p,self.m)
            if d is not None:
                self.stats['dual']+=1;return (g.kind=='forall' if g.kind in ('exists','forall') else 0),{'op':'statistic','mode':'dual','terms':d}
        order=D.order(p,self.m);machine=S.Machine(p,self.m,order);v,stats=machine.run();self.stats.update({k:z for k,z in stats.items() if isinstance(z,int)})
        if machine.witness is not None and g.kind in ('exists','forall'):
            self.stats['witness']+=1;return v,{'op':'statistic','mode':'witness','values':machine.witness}
        return v,{'op':'statistic','mode':'recurrence','order':order}
    def finite(self,g,program=None):
        self.m.pay('finite_instruction');e=g.e
        if program is not None:
            op=program['op']
            if op=='project':
                h,trace=g.project()
                if trace!=program['trace'] or not trace:raise K.Invalid('projection trace')
                v,_=self.finite(h,program['body']);return v,program
            if op=='product':return self.product(g,program)
            if op=='fibre':
                if g.weights or type(program['slot'])is not int or program['slot'] not in g.live:raise K.Invalid('fibre reduction type')
                f=N.Fibre(e,program['slot'],N.conjuncts(e,g.c),g.s);v,s=f.reduce([x for x in g.live if x!=program['slot']],g.kind);self.stats.update(s);return v,program
            if op=='network':
                n=G.Network(g);v,_,s=n.execute(program['proof']);return v,program
            if op=='statistic':return self.statistic(g,program)
            if op=='cover':
                from . import cover_transform as A
                if g.weights or g.kind not in ('minimum','maximum'):raise K.Invalid('cover aggregate type')
                p=A.construct(e,g.c,g.s,g.kind);return A.check(p,program['proof'],self.m),program
            if op=='lazy':
                v,_=L.VM(e,g.kind).init(g.c,g.s,list(g.weights),set(g.live));return v,program
            raise K.Invalid('unknown finite instruction')
        fs=g.factors();source=g.size()
        # Candidate transformations are produced from the denotation.
        # Split independent scopes, discover quotient, and then generate
        # local reductions/relations. Each constructor may create another
        # denotation and recursively invoke the same scheduler.
        if len(g.live)>1 and len(g.live)<=sum(len(e.deps[i]) for r,i in fs)+1:
            groups=component_goals(g)
            if groups and (g.kind!='total' or len(groups)<=8):
                self.stats['product']+=1;return self.product(g,groups=groups)
        if not g.weights and any(isinstance(e.slots[v],range) and len(e.slots[v])>4 for v in g.live):
            h,trace=g.project()
            if trace:
                self.stats['project']+=1;self.stats['projected_coordinates']+=len(trace);v,pr=self.finite(h);return v,{'op':'project','trace':trace,'body':pr}
        # Fibre candidates need only prove their own exact obligation.
        if not g.weights and source:
            for v in sorted(g.live,key=lambda v:(-len(e.slots[v]),v)):
                d=e.slots[v]
                if not isinstance(d,range) or d.step!=1 or source//len(d)>self.m.cap-self.m.paid or len(d)<=2:continue
                try:f=N.Fibre(e,v,N.conjuncts(e,g.c),g.s)
                except U.Unsupported:continue
                v0,s=f.reduce([x for x in g.live if x!=v],g.kind);self.stats.update(s);self.stats['fibre']+=1
                return v0,{'op':'fibre','slot':v}
        # A sparse network can compose independently chosen local
        # materializations and bucket contraction. Dense local work
        # estimate is advisory; actual budget is charged at execution.
        local=sum(math.prod(len(e.slots[v]) for v in e.deps[i]) for r,i in fs)
        if (g.weights or len(g.live)<=5) and local<=4*(self.m.cap-self.m.paid):
            n=G.Network(g,self.observations);v,pr,s=n.execute(library=self.library)
            self.stats['network']+=1;self.stats['template_calls']+=s['template_calls'];self.stats['peak_rows']=max(self.stats['peak_rows'],s['peak_rows'])
            for f in s['factors']:
                self.stats['local_'+f['instruction']['op']]+=1
            return v,{'op':'network','proof':pr}
        if not g.weights and g.kind in ('minimum','maximum') and all(len(d)==2 for d in e.slots):
            from . import cover_transform as A
            try:
                p=A.construct(e,g.c,g.s,g.kind);search=A.Search(p,self.m,None);pr=search.proof();v=p['sign']*(p['offset']+A.weight(pr['witness'],p['gain']));return v,{'op':'cover','proof':pr}
            except U.Unsupported:pass
        if not g.weights and g.live==tuple(range(len(e.slots))) and sum(len(e.slots[v]) for v in g.live)<self.m.cap-self.m.paid:
            return self.statistic(g)
        v,_=L.VM(e,g.kind).init(g.c,g.s,list(g.weights),set(g.live));return v,{'op':'lazy'}
    def product(self,g,program=None,groups=None):
        gs=component_goals(g) if groups is None else groups
        if len(gs)<2:raise K.Invalid('not independent product')
        if program is not None and len(gs)!=len(program['children']):raise K.Invalid('product partition size')
        cs=[];vals=[]
        for k,h in enumerate(gs):
            p=program['children'][k] if program is not None else None
            if g.kind=='total':
                mass=N.Goal(h.e,h.c,None,'count',h.live,h.weights)
                n,p1=self.finite(mass,p['mass'] if p is not None else None)
                v,p2=self.finite(h,p['total'] if p is not None else None)
                vals.append((n,v));cs.append({'mass':p1,'total':p2})
            else:
                v,pr=self.finite(h,p);vals.append(v);cs.append(pr)
        return combine(g.kind,vals),{'op':'product','children':cs}

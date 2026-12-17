"""CP38: acquired B constructors become checked typed service calls.

Abstraction and recursive composition manipulate constructor descriptions,
not mathematical values, inverse operations or domain elements. Every
fresh service returns B data; the consuming proof edge is independently
checked. The live proof adapter uses the existing numeric syntax type.
"""
from itertools import combinations,permutations
from . import base_objects as O, dependent_build as DB, scoped_proof as C, goal_construction as GD
from .program_kernel import Invalid

MAX_PLANS=64
MAX_DEMANDS=8
MAX_OFFERS=64
MAX_SLOTS=4
MAX_NODES=48
MAX_DEPTH=6

def lift(a,m,body,source,ty):
    """General B projection/constructor code -> typed structural service.

    Every varying leaf is a parameter; only pre-existing application
    heads may remain as literals. Repeated paths share a single input.
    """
    slots=[];count=0
    def go(e,depth):
        nonlocal count
        count+=1;m.pay('compose_lift_node')
        if count>MAX_NODES or depth>=MAX_DEPTH:raise Invalid('constructor lift cap')
        if e.op=='choice/project':
            path,=O.need(e,e.op,1)
            if path.kind!='tuple' or len(path.args)>GD.MAX_DEPTH:raise Invalid('constructor slot path')
            value=GD.at(source,tuple(i.atom for i in path.args))
            DB.typecheck(a,m,ty,value,{})
            if path not in slots:
                if len(slots)>=MAX_SLOTS:raise Invalid('constructor slot cap')
                slots.append(path)
            return a.call('build/input',a.atom(slots.index(path)))
        k,xs=O.need(e,'choice/make',2)
        if k.kind!='symbol' or xs.kind!='tuple':raise Invalid('constructor lift body')
        children=[]
        for i,x in enumerate(xs.args):
            if x.op=='choice/head':
                h,=O.need(x,x.op,1)
                if i!=0 or k.atom!='apply' or h.kind!='symbol':raise Invalid('constructor lift head')
                children.append(a.call('build/literal',h))
            else:children.append(go(x,depth+1))
        return a.call('build/B-make',k,a.seq(*children))
    code=go(body,0)
    if not slots:raise Invalid('constructor lift has no input')
    d=DB.service_definition(a,(ty,)*len(slots),(),code,ty)
    DB.template_shape(a,d)
    values=tuple(GD.at(source,tuple(i.atom for i in path.args)) for path in slots)
    output=DB.resolve(a,m,DB.instantiate(a,code,values,0),(),{})
    DB.typecheck(a,m,ty,output,{})
    return d,a.seq(*slots),output

def callable_origin(a,m,e):
    if e.op not in ('definition/choice-origin','definition/choice-origin-single','definition/choice-origin-composed'):
        raise Invalid('not acquired constructor origin')
    _,program,p,_=O.need(e,e.op,4)
    g,r,payload,_=O.need(p,'proof/step',4)
    guard,b,result_shape=O.need(program,'definition/B-construction',3)
    k,xs=O.need(b,'choice/make',2)
    if k is not a.symbol('tuple') or xs.kind!='tuple' or len(xs.args)!=1 or r is not a.symbol('exists-intro') or payload.kind!='tuple' or len(payload.args)!=1:raise Invalid('constructor return adapter')
    d,slots,value=lift(a,m,xs.args[0],g,a.call('type/numeric-syntax'))
    if not 2<=len(slots.args)<=MAX_SLOTS or value is not payload.args[0]:raise Invalid('constructor source rehearsal')
    return a.call('compose/callable',e,d,slots,xs.args[0])

def catalogue(a,m,entries):
    rows=[];seen=set()
    for e in entries:
        try:row=callable_origin(a,m,e)
        except Invalid:continue
        # Canonical service identity deduplicates identical code, not terms.
        if row.args[1] in seen:continue
        seen.add(row.args[1]);rows.append(row)
    return a.seq(*sorted(rows,key=lambda row:-len(row.args[2].args)))

def trees(a,m,leaves,callables):
    """All proper ordered partitions and acquired call arities compete."""
    m.pay('compose_subrequest')
    if len(leaves)==1:
        yield a.call('compose/leaf',leaves[0]);return
    for row in callables:
        n=len(row.args[2].args)
        if n>len(leaves):continue
        for cuts in combinations(range(1,len(leaves)),n-1):
            edges=(0,*cuts,len(leaves))
            def children(i,prefix):
                if i==n:
                    yield a.call('compose/call',row,a.seq(*prefix));return
                for child in trees(a,m,leaves[edges[i]:edges[i+1]],callables):yield from children(i+1,(*prefix,child))
            yield from children(0,())

def compile_plan(a,m,t,demand,tree,callables):
    """Compile call tree to actual ordinary service subrequests/registers.

    The composed service receives only fresh B operands. Its registers
    return independently checked child-service receipts, never proof facts.
    Also reify exactly the flattened projected B code for later learning.
    """
    g,sources,_,_=GD.parts(a,m,demand);paths=tuple(x.args[0] for x in sources)
    typ=a.call('type/numeric-syntax');anchor=a.call('build/input',a.atom(0))
    registers=[];used=set();calls=[];count=0
    def go(x):
        nonlocal count
        count+=1;m.pay('compose_plan_node')
        if count>MAX_NODES:raise Invalid('composition node cap')
        if x.op=='compose/leaf':
            path,=O.need(x,x.op,1)
            if path not in paths or path in used:raise Invalid('composition source reuse')
            used.add(path);i=paths.index(path)
            return a.call('build/input',a.atom(i+1)),a.call('choice/project',path)
        row,children=O.need(x,'compose/call',2)
        if row not in callables.args or children.kind!='tuple' or len(children.args)!=len(row.args[2].args):raise Invalid('foreign composed callable')
        e,definition,slots,source_body=row.args
        rs=tuple(go(c) for c in children.args)
        sig=a.call('type/callable',definition.args[0],definition.args[3])
        step=a.call('build/typed-invoke',anchor,a.call('build/literal',definition),
                    a.call('build/tuple',a.seq(*(r[0] for r in rs))),a.call('build/literal',sig))
        if len(registers)>=DB.MAX_STEPS:raise Invalid('composition register cap')
        i=len(registers);registers.append(step);calls.append(e)
        result=a.call('build/typed-value',a.call('build/ref',a.atom(i)),a.call('build/literal',a.call('type/service-result',sig)))
        def replace(b):
            m.pay('compose_code_node')
            if b.op=='choice/project':
                path,=b.args
                return rs[slots.args.index(path)][1]
            k,xs=O.need(b,'choice/make',2)
            return a.call('choice/make',k,a.seq(*(y if y.op=='choice/head' else replace(y) for y in xs.args)))
        return result,replace(source_body)
    out,code=go(tree)
    if not calls or len(used)<2:raise Invalid('composition requires acquired call')
    definition=DB.service_definition(a,(a.call('type/proof-request'),)+(typ,)*len(paths),registers,out,typ)
    DB.template_shape(a,definition)
    args=(t,*(GD.at(g,tuple(i.atom for i in path.args)) for path in paths))
    task=DB.service_task(a,t,definition,args)
    DB.service_parts(a,task,m,{})
    return a.call('compose/plan',tree,task,code,a.seq(*calls))

def plans(a,m,t,demand,entries,limit=MAX_PLANS):
    if type(limit) is not int or not 1<=limit<=MAX_PLANS:raise Invalid('composition plan cap')
    g,sources,_,_=GD.parts(a,m,demand)
    rows=catalogue(a,m,entries)
    if not rows.args:return a.seq()
    paths=tuple(x.args[0] for x in sources)
    output=[];seen=set()
    for n in range(len(paths),1,-1):
        for group in combinations(paths,n):
            for order in permutations(group):
                for tree in trees(a,m,order,rows.args):
                    try:plan=compile_plan(a,m,t,demand,tree,rows)
                    except Invalid:continue
                    if plan.args[2] in seen:continue
                    seen.add(plan.args[2]);output.append(plan)
                    if len(output)>=limit:return a.seq(*output)
    return a.seq(*output)

def checked_service(a,m,record,task,memo):
    """Validate actual service receipt and its typed checked register vector."""
    t,v,p=O.need(record,'task/result',3)
    if t is not task or memo.get(t) is not record or DB.binding(a,m,t,p,memo) is not v:
        raise Invalid('composition result not checked')
    return O.need(v,'result/checked-service',1)[0]

def portable_service(a,m,r):
    """Reconstruct only the explicit checked service dependency receipts.

    No proof memo is carried to a new live task. Used solely for rehearsal
    of the recorded origin; this receipt tree contains data services only.
    """
    memo={};active=set()
    def go(row,depth):
        if depth>=MAX_DEPTH or row in active or len(memo)>=16:raise Invalid('composition receipt cap')
        t,v,p=O.need(row,'task/result',3)
        if t.op!='task/service':raise Invalid('composition origin non-service dependency')
        if t in memo:
            if memo[t] is not row:raise Invalid('composition duplicate receipt')
            return
        active.add(row)
        bound,children,_=O.need(p,'evidence/checked-construction',3)
        if bound is not t or children.kind!='tuple':raise Invalid('composition evidence binding')
        for child in children.args:go(child,depth+1)
        active.remove(row)
        if DB.binding(a,m,t,p,memo) is not v:raise Invalid('composition service replay')
        memo[t]=row
    go(r,0)
    return memo

def use_parts(a,m,use,entries):
    o,r=O.need(use,'compose/use',2)
    t,demand,origins,plan,index,service,key,edge=O.need(o,'compose/offer',8)
    if origins.kind!='tuple' or len(set(origins.args))!=len(origins.args) or any(e not in entries for e in origins.args):raise Invalid('unearned composition origins')
    GD.verify_proof_demand(a,m,t,demand)
    if type(index.atom) is not int or not 0<=index.atom<MAX_PLANS:raise Invalid('composition cursor')
    prefix=plans(a,m,t,demand,origins.args,index.atom+1)
    if len(prefix.args)!=index.atom+1 or prefix.args[-1] is not plan:raise Invalid('composition recipe not generated')
    _,task,code,calls=O.need(plan,'compose/plan',4)
    memo=portable_service(a,m,service);value=checked_service(a,m,service,task,memo)
    rule,payload,needs=O.need(edge,'agenda/edge',3)
    bound,v,p=O.need(r,'task/result',3)
    if bound is not t or v is not C.result_value(a,t) or rule is not a.symbol('exists-intro') or payload is not a.seq(value) or p.args[1:3]!=edge.args[:2] or C.checked_premises(a,m,t,rule.atom,payload.args)!=needs.args:raise Invalid('composition proof binding')
    C.replay(a,m,t,p)
    return t,code,p

class Book:
    def __init__(self,a,m,enabled=False):
        self.a,self.m,self.enabled=a,m,enabled
        self.demands={};self.offers={};self.used={};self.retired={}
    def create(self,t,entries):
        if not self.enabled or not entries or len(self.demands)>=MAX_DEMANDS or t in self.demands:return None
        a,m=self.a,self.m
        try:
            d=GD.proof_demand(a,m,t)
            if d is None:return None
            rows=plans(a,m,t,d,entries)
        except Invalid:return None
        if not rows.args:return None
        space=a.call('compose/space',t,d,a.seq(*entries),rows);self.demands[t]=space;return space
    def offer(self,j,space,plan,i,record,memo):
        a,m=self.a,self.m;t,d,origins,rows=O.need(space,'compose/space',4)
        edge,k=O.need(j.state,'worklet/edge',2)
        rule,payload,needs=O.need(edge,'agenda/edge',3)
        value=checked_service(a,m,record,plan.args[1],memo)
        if self.demands.get(t) is not space or type(i) is not int or not 0<=i<len(rows.args) or rows.args[i] is not plan or j.lane!='compose' or j.task is not t or k.atom!=0 or j.key in self.offers or len(self.offers)>=MAX_OFFERS or rule is not a.symbol('exists-intro') or payload is not a.seq(value) or needs.args!=C.checked_premises(a,m,t,rule.atom,payload.args):raise Invalid('unbound composed offer')
        o=a.call('compose/offer',t,d,origins,plan,a.atom(i),record,j.key,edge);self.offers[j.key]=o;return o
    def consume(self,j,record,memo):
        if j.key not in self.offers:return None
        a,m=self.a,self.m;o=self.offers[j.key];t,d,origins,plan,index,service,key,edge=o.args
        if j.lane!='compose' or memo.get(t) is not record or memo.get(plan.args[1]) is not service or record.args[2].args[1:3]!=edge.args[:2] or j.state.args!=(edge,a.atom(len(edge.args[2].args))):raise Invalid('composition not consuming route')
        use=a.call('compose/use',o,record);self.used[key]=use;return use
    def retire(self,j):
        if j.key in self.offers and j.key not in self.used:self.retired[j.key]=self.offers[j.key]
    def has_state(self):return bool(self.demands)
    def snapshot(self):
        a=self.a
        return a.call('library/composed-choice-state',a.seq(*self.demands.values()),a.seq(*self.offers.values()),a.seq(*self.used.values()),a.seq(*self.retired.values()))
    @classmethod
    def restore(cls,a,m,enabled,s,memo,agenda,entries):
        b=cls(a,m,enabled)
        if s is None:return b
        if not enabled:raise Invalid('composition disabled')
        demands,offers,uses,retired=O.need(s,'library/composed-choice-state',4)
        if any(x.kind!='tuple' for x in (demands,offers,uses,retired)) or len(demands.args)>MAX_DEMANDS or len(offers.args)>MAX_OFFERS:raise Invalid('composition checkpoint cap')
        for space in demands.args:
            t,d,origins,rows=O.need(space,'compose/space',4);GD.verify_proof_demand(a,m,t,d)
            if t in b.demands or origins.kind!='tuple' or len(set(origins.args))!=len(origins.args) or any(e not in entries for e in origins.args) or plans(a,m,t,d,origins.args) is not rows:raise Invalid('foreign composition space')
            b.demands[t]=space
        for o in offers.args:
            t,d,origins,plan,i,r,key,edge=O.need(o,'compose/offer',8);space=b.demands.get(t)
            n,=O.need(key,'worklet/id',1);rule,payload,needs=O.need(edge,'agenda/edge',3)
            if space is None or space.args[1:3]!=(d,origins) or type(i.atom) is not int or not 0<=i.atom<len(space.args[3].args) or space.args[3].args[i.atom] is not plan or key in b.offers or type(n.atom) is not int or not 0<=n.atom<agenda.next_id or rule is not a.symbol('exists-intro') or payload is not a.seq(checked_service(a,m,r,plan.args[1],memo)) or needs.args!=C.checked_premises(a,m,t,rule.atom,payload.args):raise Invalid('foreign composition offer')
            b.offers[key]=o
        for u in uses.args:
            o,r=O.need(u,'compose/use',2);key=o.args[6]
            t,_,_=use_parts(a,m,u,entries)
            if b.offers.get(key) is not o or key in b.used or memo.get(t) is not r:raise Invalid('foreign composition use')
            b.used[key]=u
        for o in retired.args:
            key=o.args[6]
            if b.offers.get(key) is not o or key in b.used or key in b.retired:raise Invalid('foreign composition retirement')
            b.retired[key]=o
        for key,o in b.offers.items():
            j=agenda.jobs.get(key)
            if j is None:
                if key not in b.used and key not in b.retired:raise Invalid('missing composed outcome')
            elif key in b.used or key in b.retired or j.task is not o.args[0] or j.kind!='edge' or j.lane!='compose' or j.state.args[0] is not o.args[7]:raise Invalid('foreign composed worklet')
        return b

"""Goal-parametric typed construction. Same term language; cuts and pointwise
design differ only in their checked obligation, not the production grammar.
All typed compositions eligible. Work-weighted fair queue adapts to observed
loss improvement, retaining all productions and their measured payoff.
"""
import collections,heapq,itertools,math,time
from . import mission as M,growth as G,open_growth as O,interface_search as I
def context(d,cap=None):
    t=M.contract(d);ty=[];dom=[]
    for s in t['inputs']:
        if set(s)!={'type','values'} or s['type'] not in G.TYPE:raise G.Invalid('input domain')
        v=tuple(G.decode_data(x) for x in s['values'])
        if not v or any(not G.typed(x,s['type']) for x in v) or len(set(v))!=len(v):raise G.Invalid('input values')
        ty.append(s['type']);dom.append(v)
    if not ty:raise G.Invalid('empty input interface')
    if cap is not None and math.prod(map(len,dom))>cap:raise G.SearchStop('grid exceeds paid cap')
    ty=tuple(ty);rows=tuple(itertools.product(*dom));t=I.cut_task(t) if t['kind']=='auto_cut' else t
    out,accept,obs=G.make_check(t,ty,rows)
    if obs is not None:return ty,rows,out,accept,obs,lambda v:O.loss(v,obs)
    fn=G.finite_bool(G.R.decode(t['condition']),tuple('x'+str(i) for i in range(len(ty)))+('result',))
    env=[G.env_of(r) for r in rows]
    def loss(v):
        checks=[fn(dict(e,result=x)) for e,x in zip(env,v)]
        if any(type(x) is not bool for x in checks):raise G.Invalid('not Boolean contract')
        return sum(not x for x in checks)
    return ty,rows,out,accept,None,loss
def verify(d,c):
    ty,rows,out,accept,obs,loss=context(d)
    if c['task_digest']!=M.digest(d):raise G.Invalid('foreign certificate')
    if c['kind']=='construction_obstruction_v185':
        if obs is None or I.global_obstruction(obs)!=c['obstruction'] or c['obstruction'] is None:raise G.Invalid('bad obstruction')
        return dict(rows=len(rows),obstruction=c['obstruction'])
    if c['kind']!='construction_v185':raise G.Invalid('unknown construction proof')
    defs=O.validate_catalogue(dict(kind='v184_definitions',entries=c['definitions']))
    p=G.decode_data(c['program'])
    if G.infer(p,ty,defs)!=out or O.used_names(p,defs)!=set(defs):raise G.Invalid('type/dependency')
    v=tuple(O.scalar(p,r,defs) for r in rows)
    if any(not G.typed(x,out) for x in v) or not accept(v) or loss(v)!=0:raise G.Invalid('contract failure')
    if c['rows']!=len(rows) or c['expanded_cost']!=O.primitive_cost(p,defs):raise G.Invalid('construction accounting')
    return dict(rows=len(rows),output=out,strict_cut=obs is not None,contract=True)
def solve(d,cap,seconds,cat=None,adaptive=True):
    if cat is None:cat=O.empty()
    m=I.Meter(cap,time.monotonic()+seconds);stats=collections.Counter();prod={};seeded=[];progress=[];reg=collections.defaultdict(list);seen={t:set() for t in G.TYPE};cache={}
    best=None;best_loss=None;hit=None;cert=None;depth=0;defs={};ty=();rows=();reason='unresolved';out=None
    def add(t,e,v,k):
        nonlocal best,best_loss,hit
        if v in seen[t]:return 0
        seen[t].add(v);stats['states']+=1;l=None;gain=0
        if t==out:
            stats['score_rows']+=len(rows);l=loss(v)
            if best_loss is None or l<best_loss:
                gain=(len(rows)+2 if best_loss is None else best_loss)-l
                best=e;best_loss=l;progress.append(dict(paid=m.paid,loss=l,program=e,depth=k))
                if l==0:hit=e;raise G.SearchStop('found')
        reg[t,k].append((e,v,l));return gain
    def seed(e):
        if e in cache:return cache[e]
        if e[0]=='arg':v=columns[e[1]]
        elif e[0]=='const':v=(e[2],)*len(rows)
        else:
            vs=tuple(seed(a) for a in e[2:]);m.charge('seed_primitive');stats['primitive_rows']+=len(rows);v=G.vector_op(e[1],vs)
        m.charge('seed_register');cache[e]=v;seeded.append(e);add(G.infer(e,ty,{}),e,v,0);return v
    def harvest(u):
        m.charge('syntax_node')
        children=() if u.op in ('var','const') else tuple(harvest(a) if isinstance(a,G.T.Node) else None for a in u.args)
        e=O.compile_node(u,ty,children)
        if e is not None:seed(e)
        return e
    def stream(ins,k):
        for ks in G.comps(k-1,len(ins)):
            m.charge('agenda_group');pools=[reg[t,i] for t,i in zip(ins,ks)]
            if all(pools):
                pools=[sorted(p,key=lambda a:a[2]) if t==out else p for p,t in zip(pools,ins)]
                yield from itertools.product(*pools)
    try:
        ty,rows,out,accept,obs,loss=context(d,cap)
        if obs is not None:
            bad=I.global_obstruction(obs,m)
            if bad:cert=dict(kind='construction_obstruction_v185',task_digest=M.digest(d),obstruction=bad);reason='verified obstruction'
        else:m.charge('contract_rows',len(rows))
        if cert is None:
            defs=O.validate_catalogue(cat,m);columns=tuple(tuple(r[i] for r in rows) for i in range(len(ty)))
            for i,t in enumerate(ty):seed(('arg',i))
            for t,v in O.SEEDS:seed(('const',t,v))
            for k in (('condition',) if 'condition' in d else ('antecedent','alternative','conclusion')):harvest(G.R.decode(d[k]))
            rules=[('op',n,ins,t) for n,(ins,t) in G.PRIMITIVES.items()]+[('call',n,tuple(x['inputs']),x['output']) for n,x in defs.items()]
            for k,n,ins,t in rules:prod[n]=dict(kind=k,inputs=ins,output=t,attempts=0,work=0,gain=0)
            for depth in itertools.count(1):
                m.charge('layer')
                # Weighted virtual finish times: measured work / observed payoff;
                # every unfinished production remains in the heap, no top-k.
                h=[(0.,i,stream(ins,depth)) for i,(_,_,ins,_) in enumerate(rules)];heapq.heapify(h)
                while h:
                    m.charge('schedule');f,i,s=heapq.heappop(h);k,n,ins,t=rules[i];p=prod[n];before=m.paid
                    args=next(s,None)
                    if args is None:continue
                    m.charge('candidate');p['attempts']+=1;e=(k,n,*(a[0] for a in args));vs=tuple(a[1] for a in args)
                    gain=0
                    if k=='op' and n in G.COMMUTATIVE and G.canon(e[2])>G.canon(e[3]):stats['commutative_skips']+=1
                    else:
                        if k=='call':stats['call_trials']+=1;v=O.vector(defs[n]['body'],vs,len(rows),defs,m,stats)
                        else:stats['primitive_rows']+=len(rows);v=G.vector_op(n,vs)
                        gain=add(t,e,v,depth)
                    paid=m.paid-before;p['work']+=paid;p['gain']+=gain
                    weight=1+p['gain']/(1+p['work']) if adaptive else 1
                    heapq.heappush(h,(f+max(1,paid)/weight,i,s))
    except G.SearchStop as ex:
        reason=str(ex)
        if hit is not None:
            names=O.used_names(hit,defs);cert=dict(kind='construction_v185',task_digest=M.digest(d),program=hit,definitions=[v for k,v in defs.items() if k in names],rows=len(rows),expanded_cost=O.primitive_cost(hit,defs));reason='verified construction'
    except (ValueError,ArithmeticError,TypeError,KeyError,IndexError,RecursionError) as ex:
        reason='unsupported: '+str(ex)
    status='certified_construction' if cert and cert['kind']=='construction_v185' else 'certified_obstruction' if cert else 'unresolved'
    return dict(status=status,reason=reason,paid=m.paid,counts=dict(m.count),stats=dict(stats),catalogue_digest=G.digest(cat),depth=depth,best_loss=best_loss,best_program=best,progress=progress,productions=prod,seed_programs=seeded,certificate=cert,verification=verify(d,cert) if cert else None)
def promote(d,r,cat,cap,seconds):
    if r['status']!='certified_construction':return cat,[],0
    verify(d,r['certificate']);ty,*_=context(d)
    m=I.Meter(cap,time.monotonic()+seconds)
    entries=list(cat['entries']);added=[]
    try:
        defs=O.validate_catalogue(cat,m)
        for u in G.walk_expr(G.decode_data(r['certificate']['program'])):
            if u[0] not in ('op','call'):continue
            ids=[]
            def abstract(x):
                m.charge('promotion_node')
                if x[0]=='arg':
                    if x[1] not in ids:ids.append(x[1])
                    return ('arg',ids.index(x[1]))
                if x[0]=='const':return x
                return (x[0],x[1],*(abstract(a) for a in x[2:]))
            b=abstract(u);ins=tuple(ty[i] for i in ids);out=G.infer(b,ins,defs)
            if b[2:]==tuple(('arg',i) for i in range(len(ins))):continue
            name=O.identity(ins,out,b)
            if name not in defs:
                z=dict(name=name,inputs=ins,output=out,body=b);defs[name]=z;entries.append(z);added.append(name)
    except G.SearchStop:pass
    return dict(kind='v184_definitions',entries=entries),added,m.paid

"""V184: open typed compositional search and transferable exact definitions.
No feature/arity/dimension/depth/catalogue ceiling in this path. Inputs and
definitions have trusted types. Work and wall budgets still finite.
"""
import collections,itertools,json,math,operator,time
from pathlib import Path
from . import growth as G,interface_search as I
NEW=('v184-open','v184-obligation','v184-open-transfer','v184-obligation-transfer')
CONTROLS=('v180-raw','v180-witness','v181-direct','v181-adaptive','v183-debt')
MODES=CONTROLS+NEW
SEEDS=(('int',0),('int',1),('int',-1),('bool',False),('bool',True))
OPS={'add':operator.add,'sub':operator.sub,'mul':operator.mul,'neg':operator.neg,
     'lt':operator.lt,'le':operator.le,'eq_i':operator.eq,'eq_b':operator.eq,'not':operator.not_,
     'and':lambda a,b:a and b,'or':lambda a,b:a or b,
     'if_i':lambda p,a,b:a if p else b,'if_b':lambda p,a,b:a if p else b,
     'pair':lambda a,b:(a,b),'first':lambda a:a[0],'second':lambda a:a[1]}

def problem(task,cap=None):
    t=I.cut_task(task);types=[];domains=[]
    if not isinstance(t['inputs'],list) or not t['inputs']:raise G.Invalid('input interface')
    for v in t['inputs']:
        if set(v)!={'type','values'} or v['type'] not in G.TYPE or not v['values']:raise G.Invalid('input domain')
        vals=tuple(G.decode_data(x) for x in v['values'])
        if not all(G.typed(x,v['type']) for x in vals) or len(set(vals))!=len(vals):raise G.Invalid('input values')
        types.append(v['type']);domains.append(vals)
    if cap is not None and math.prod(map(len,domains))>cap:raise G.SearchStop('grid exceeds paid budget')
    types=tuple(types);rows=tuple(itertools.product(*domains));_,accepts,obs=G.make_check(t,types,rows)
    return types,rows,accepts,obs

def empty():return dict(kind='v184_definitions',entries=[])
def identity(inputs,output,body):return 'object_'+G.digest(dict(inputs=list(inputs),output=output,body=body))
def validate_catalogue(data,m=None):
    if not isinstance(data,dict) or set(data)!={'kind','entries'} or data['kind']!='v184_definitions' or not isinstance(data['entries'],list):raise G.Invalid('catalogue schema')
    defs={}
    for d in data['entries']:
        if set(d)!={'name','inputs','output','body'}:raise G.Invalid('definition schema')
        b=G.decode_data(d['body']);ins=tuple(d['inputs']);out=d['output']
        if m:
            for _ in G.walk_expr(b):m.charge('definition_node')
        if any(t not in G.TYPE for t in ins) or out not in G.TYPE or G.infer(b,ins,defs)!=out:raise G.Invalid('definition type')
        if identity(ins,out,b)!=d['name'] or d['name'] in defs:raise G.Invalid('definition identity')
        defs[d['name']]=dict(d,body=b,inputs=ins)
    return defs

def scalar(e,row,defs):
    tag,k,*args=e
    if tag=='arg':return row[k]
    if tag=='const':return args[0]
    v=tuple(scalar(a,row,defs) for a in args)
    if tag=='call':return scalar(defs[k]['body'],v,defs)
    return OPS[k](*v)

def vector(e,vs,n,defs,m=None,stats=None):
    tag,k,*args=e
    if tag=='arg':return vs[k]
    if tag=='const':return (args[0],)*n
    vals=tuple(vector(a,vs,n,defs,m,stats) for a in args)
    if tag=='call':return vector(defs[k]['body'],vals,n,defs,m,stats)
    if m:m.charge('macro_primitive')
    if stats is not None:stats['primitive_rows']+=n
    return G.vector_op(k,vals)

def primitive_cost(e,defs,argcosts=None):
    tag,k,*a=e
    if tag=='arg':return 0 if argcosts is None else argcosts[k]
    if tag=='const':return 0
    cs=tuple(primitive_cost(x,defs,argcosts) for x in a)
    if tag=='call':return primitive_cost(defs[k]['body'],defs,cs)
    return 1+sum(cs)

def used_names(e,defs):
    found=set()
    def visit(v):
        for u in G.walk_expr(v):
            if u[0]=='call' and u[1] not in found:
                found.add(u[1]);visit(defs[u[1]]['body'])
    visit(e);return found

def certificate(task,p,defs,rows):
    names=used_names(p,defs)
    d=[dict(v) for k,v in defs.items() if k in names]
    return dict(kind='v184_open_cut',task_digest=G.digest(task),program=p,definitions=d,
                used_names=sorted(names),grammar_cost=G.cost(p),primitive_cost=primitive_cost(p,defs),rows=len(rows))

def verify(task,c):
    ty,rows,accept,obs=problem(task)
    if c['task_digest']!=G.digest(task):raise G.Invalid('wrong task')
    if c['kind']=='v180_global_obstruction':
        if I.global_obstruction(obs)!=c['obstruction'] or c['obstruction'] is None:raise G.Invalid('bad obstruction')
        return dict(rows=len(rows),obstruction=c['obstruction'])
    if c['kind']!='v184_open_cut':raise G.Invalid('wrong certificate')
    defs=validate_catalogue(dict(kind='v184_definitions',entries=c['definitions']));p=G.decode_data(c['program'])
    if G.infer(p,ty,defs)!='bool' or sorted(used_names(p,defs))!=c['used_names'] or set(defs)!=set(c['used_names']):raise G.Invalid('type or dependency')
    if c['rows']!=len(rows) or c['grammar_cost']!=G.cost(p) or c['primitive_cost']!=primitive_cost(p,defs):raise G.Invalid('accounting')
    v=tuple(scalar(p,r,defs) for r in rows)
    if not all(type(x) is bool for x in v) or not accept(v):raise G.Invalid('finite cut not valid')
    return dict(rows=len(rows),both_implications=True,strict=True)

def compile_node(u,types,children):
    """Generic syntax lowering for supplied typed primitive language.
    Unsupported contract operations are not invented; their supported children
    can still be discovered. No special handling of A, B or C positions.
    """
    name=u.op;a=u.args
    if name=='var':
        try:i=int(a[0][1:]);return ('arg',i) if a[0]=='x'+str(i) and 0<=i<len(types) else None
        except (ValueError,TypeError):return None
    if name=='const':
        for t in G.TYPE:
            if G.typed(a[0],t):return ('const',t,a[0])
        return None
    if any(e is None for e in children):return None
    ts=tuple(G.infer(e,types,{}) for e in children)
    if name in ('eq','ne') and len(ts)==2 and ts[0]==ts[1] and ts[0] in ('int','bool'):
        e=('op','eq_i' if ts[0]=='int' else 'eq_b',*children)
        return e if name=='eq' else ('op','not',e)
    if name=='index' and len(children)==2 and ts[0]=='pair' and children[1] in (('const','int',0),('const','int',1)):
        return ('op','first' if children[1][2]==0 else 'second',children[0])
    if name=='tuple':name='pair'
    if name=='if' and len(ts)==3 and ts[1]==ts[2]:name='if_i' if ts[1]=='int' else 'if_b'
    if name in ('and','or') and len(children)>2 and all(t=='bool' for t in ts):
        e=children[0]
        for x in children[1:]:e=('op',name,e,x)
        return e
    if name in G.PRIMITIVES and G.PRIMITIVES[name][0]==ts:return ('op',name,*children)
    return None

def loss(v,obs):
    a,b,c=obs
    return sum(int((x and not y) or ((y or z) and not w)) for x,y,z,w in zip(a,v,b,c))+int(not any(y and w and not x for x,y,w in zip(a,v,c)))+int(not any(w and not x and not y for x,y,w in zip(a,v,c)))

def solve(task,mode,cap=30000,budget=6,catalogue=None):
    if mode not in NEW or cap<1 or budget<=0:raise G.Invalid('mode or budget')
    if catalogue is None:catalogue=empty()
    if not mode.endswith('transfer') and catalogue!=empty():raise G.Invalid('non-transfer got definitions')
    start=time.monotonic();m=I.Meter(cap,start+budget);stats=collections.Counter()
    reg=collections.defaultdict(list);seen={t:set() for t in G.TYPE};seed_cache={};best=None;best_loss=None;hit=None;cert=None
    reason='unresolved';depth=0;complete=0;progress=[];seed_programs=[];defs={};types=();rows=();obs=None
    def add(t,e,v,k):
        nonlocal best,best_loss,hit
        if v in seen[t]:return
        seen[t].add(v);stats['states']+=1
        l=None
        if t=='bool':
            stats['score_rows']+=len(v);l=loss(v,obs)
            if best_loss is None or l<best_loss:
                best=e;best_loss=l;progress.append(dict(paid=m.paid,loss=l,program=e,layer=k))
        reg[t,k].append((e,v,l))
        if l==0:hit=e;raise G.SearchStop('found')
    def seed(e):
        if e in seed_cache:return seed_cache[e]
        # Each distinct literal subtree is evaluated once, including lowering.
        if e[0]=='arg':v=columns[e[1]]
        elif e[0]=='const':v=(e[2],)*len(rows)
        else:
            vs=tuple(seed(a) for a in e[2:])
            m.charge('seed_primitive');stats['primitive_rows']+=len(rows);v=G.vector_op(e[1],vs)
        m.charge('seed_register')
        seed_cache[e]=v
        seed_programs.append(e)
        add(G.infer(e,types,{}),e,v,0)
        return v
    def harvest(u):
        m.charge('syntax_node')
        if u.op in ('var','const'):children=()
        else:children=tuple(harvest(a) if isinstance(a,G.T.Node) else None for a in u.args)
        e=compile_node(u,types,children)
        if e is not None:seed(e)
        return e
    def stream(kind,name,ins,current):
        for ks in G.comps(current-1,len(ins)):
            m.charge('agenda_group')
            pools=[reg[t,k] for t,k in zip(ins,ks)]
            if not all(pools):continue
            # Generic Boolean operands ranked by checked observed loss, with
            # all alternatives retained; no fixed number of promising states.
            pools=[sorted(p,key=lambda v:v[2]) if t=='bool' else p for t,p in zip(ins,pools)]
            for args in itertools.product(*pools):
                yield args
    try:
        types,rows,accept,obs=problem(task,cap)
        bad=I.global_obstruction(obs,m)
        if bad:cert=dict(kind='v180_global_obstruction',task_digest=G.digest(task),obstruction=bad);reason='certified global obstruction'
        else:
            defs=validate_catalogue(catalogue,m)
            columns=tuple(tuple(r[i] for r in rows) for i in range(len(types)))
            for i,t in enumerate(types):seed(('arg',i))
            for t,v in SEEDS:seed(('const',t,v))
            if 'obligation' in mode:
                for key in ('antecedent','alternative','conclusion'):harvest(G.R.decode(task[key]))
            rules=[('op',name,ins,out) for name,(ins,out) in G.PRIMITIVES.items()]
            rules.extend(('call',name,tuple(d['inputs']),d['output']) for name,d in defs.items())
            for depth in itertools.count(1):
                m.charge('layer')
                streams=collections.deque((kind,name,t,stream(kind,name,ins,depth)) for kind,name,ins,t in rules)
                while streams:
                    kind,name,t,st=streams.popleft()
                    args=next(st,None)
                    if args is None:continue
                    streams.append((kind,name,t,st))
                    m.charge('candidate_trial')
                    e=(kind,name,*(a[0] for a in args));vs=tuple(a[1] for a in args)
                    if kind=='op' and name in G.COMMUTATIVE and G.canon(e[2])>G.canon(e[3]):
                        stats['commutative_skips']+=1;continue
                    if kind=='call':
                        stats['call_trials']+=1
                        v=vector(defs[name]['body'],vs,len(rows),defs,m,stats)
                    else:
                        stats['primitive_rows']+=len(rows);v=G.vector_op(name,vs)
                    add(t,e,v,depth)
                complete=depth
    except G.SearchStop as ex:
        reason=str(ex)
        if hit is not None:cert=certificate(task,hit,defs,rows);reason='certified cut'
    status='certified_cut' if cert and cert['kind']=='v184_open_cut' else 'certified_obstruction' if cert else 'unresolved'
    return dict(kind='v184_experiment',mode=mode,task_digest=G.digest(task),catalogue_digest=G.digest(catalogue),
        catalogue_size=len(catalogue['entries']),status=status,reason=reason,cap=cap,budget=budget,paid=m.paid,counts=dict(m.count),
        stats=dict(stats),depth=depth,layers_completed=complete,rows=len(rows),best_program=best,best_loss=best_loss,
        progress=progress,seed_programs=seed_programs,certificate=cert,verification=verify(task,cert) if cert else None,elapsed=time.monotonic()-start)

def promote(task,rec,catalogue,m):
    """Only exact certified programs can introduce reusable definitions.
    Free arguments are abstracted by first occurrence. No training rows,
    target clauses or task IDs are placed in the definitions.
    """
    if rec['status']!='certified_cut':return catalogue,[],False
    verify(task,rec['certificate']);types,_,_,_=problem(task)
    defs=validate_catalogue(catalogue,m);entries=list(catalogue['entries']);added=[];stopped=False
    p=G.decode_data(rec['certificate']['program'])
    def abstract(u):
        ids=[]
        def walk(v):
            m.charge('promotion_node')
            if v[0]=='arg':
                if v[1] not in ids:ids.append(v[1])
                return ('arg',ids.index(v[1]))
            if v[0]=='const':return v
            return (v[0],v[1],*(walk(a) for a in v[2:]))
        return walk(u),tuple(types[i] for i in ids)
    try:
        for u in G.walk_expr(p):
            if u[0] not in ('op','call'):continue
            b,ins=abstract(u);out=G.infer(b,ins,defs)
            # Pure forwarding of an already available production is not
            # a new construction. All other typed compositions eligible.
            if b[2:]==tuple(('arg',i) for i in range(len(ins))):continue
            k=identity(ins,out,b)
            if k in defs:continue
            d=dict(name=k,inputs=ins,output=out,body=b)
            entries.append(d);defs[k]=d;added.append(k)
    except G.SearchStop:stopped=True
    return dict(kind='v184_definitions',entries=entries),added,stopped

def solve_contract(path,budget,mode,library_path,cap):
    task=json.loads(Path(path).read_text())
    cat=json.loads(Path(library_path).read_text()) if library_path else empty()
    rec=solve(task,mode,cap,budget,cat);rec['input_sha256']=G.hashlib.sha256(Path(path).read_bytes()).hexdigest()
    return rec,'V184 '+mode+' '+rec['status']

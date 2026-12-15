"""V177 bounded synthesis of typed finite-state programs.

Supplied: finite local factor compilation, a scan / restrict / group / reduce
interpreter, register types and a few order generators. Searched: scan order,
which state registers to retain, and a structurally sufficient state interface.
This is NOT arbitrary recursive-program invention. No calls to V176 compose or
additive compose, no answer-based training. Every produced program is checked
for dependency retention and replayed from its literal term.
"""
import itertools,math,time,json,hashlib,collections
from . import terms as T, reasoning as R, projection as P, residual_count as F, additive_states as A
from . import bound_composition as B
class Unsupported(ValueError):pass
STATE_CAP=250000;TRANS_CAP=5000000
def check(deadline):
    if time.monotonic()>=deadline:raise TimeoutError('program search / replay deadline')
def digest(x):return hashlib.sha256(json.dumps(x,sort_keys=True,separators=(',',':'),default=str).encode()).hexdigest()
def compile_problem(d,deadline):
    t=R.decode(d['term']);p=d['parameters']
    if P.descriptor(t,p)!=d:raise Unsupported('descriptor mismatch')
    q,dom=t.args[:2];mode=t.op
    if mode not in ('count','exists','forall','maximum','minimum'):raise Unsupported('query kind')
    if dom.op in ('dom_sequences','dom_permutations','dom_tuples','dom_functions','dom_colourings') and mode in ('count','exists','forall'):
        keys,ds,perm,fac,false,checked,ag=F.factorize(d,deadline)
        n=len(keys)
        return dict(t=t,p=p,ds=ds,perm=perm,factors=[(s,frozenset(a)) for s,a in fac],false=false,
                    agg=[(o,l,c,tab) for o,l,c,tab in ag],score=None,ground=None,kind='indexed',
                    total=math.factorial(n) if perm else math.prod(map(len,ds)),dependencies=checked)
    if dom.op!='dom_subsets' or mode not in ('count','maximum','minimum'):raise Unsupported('unsupported finite-state object')
    # Project universal subset predicates exactly; convert conflicts to binary
    # local tables. A complete checked projection is required.
    projection=None
    try:
        P.inspect(d);projection=P.projection(d,600000);P.check_projection(projection)
        if not projection['complete']:raise Unsupported('incomplete projection')
    except P.Unsupported:pass
    if projection:
        g=tuple(R.decode(projection['ground']));n=len(g);fac=[]
        for e in projection['conflicts']:
            scope=tuple(i for i in range(n) if e['mask']>>i&1)
            if not scope:raise Unsupported('empty conflict')
            fac.append((scope,frozenset(v for v in itertools.product((0,1),repeat=len(scope)) if not all(v))))
        agg=[]
        if mode=='count':
            k=F.static(dom.args[1],p);agg=[('eq',k,0,[{0:0,1:1} for _ in g])]
        score=None if mode=='count' else [{0:0,1:1} for _ in g]
        return dict(t=t,p=p,ds=((0,1),)*n,perm=False,factors=fac,false=False,agg=agg,score=score,
                    ground=g,kind='projected',total=2**n,dependencies=len(fac),projection=projection)
    g=F.finite(dom.args[0],p);n=len(g);constraints=[];k=dom.args[1]
    if not(k.op=='const' and k.args[0] is None):constraints.append(('eq',F.static(k,p),[1]*n))
    def add(u):
        if u.op=='and':
            for a in u.args:add(a)
        elif u.op=='const' and u.args[0] is True:return
        elif u.op in ('eq','le','lt'):
            a,b=u.args;lim=F.static(b,p)-(u.op=='lt')
            if type(lim) is not int or not 0<=lim<=100000:raise Unsupported('aggregate limit')
            constraints.append(('eq' if u.op=='eq' else 'le',lim,A.aggregate(a,q,p,g)))
        else:raise Unsupported('not additive comparison')
    add(t.args[-1])
    if len(constraints)>8:raise Unsupported('aggregate cap')
    agg=[(op,l,0,[{0:0,1:w} for w in weights]) for op,l,weights in constraints]
    score=None if mode=='count' else [{0:0,1:v} for v in A.aggregate(t.args[2],q,p,g)]
    return dict(t=t,p=p,ds=((0,1),)*n,perm=False,factors=[],false=False,agg=agg,score=score,
                ground=g,kind='additive',total=2**n,dependencies=len(constraints))
def interfaces(c,order,mode):
    n=len(c['ds']);pos={i:j for j,i in enumerate(order)};last=list(range(n))
    for scope,_ in c['factors']:
        end=max(pos[i] for i in scope)
        for i in scope:last[pos[i]]=max(last[pos[i]],end)
    return [tuple(order[k] for k in range(j+1) if mode=='prefix' or last[k]>j) for j in range(n)]
def candidate_orders(c):
    n=len(c['ds']);base=tuple(range(n));yield 'source',base
    if n>1:yield 'reverse',base[::-1]
    # Greedy bounded search for narrow live interfaces; no known target order.
    if n>2:
        adjacent=[set() for _ in base]
        for scope,_ in c['factors']:
            for i in scope:adjacent[i].update(v for v in scope if v!=i)
        remaining=set(base);done=set();order=[]
        while remaining:
            def cost(v):
                after=remaining-{v};live=[i for i in done|{v} if adjacent[i]&after]
                return (sum(math.log2(max(1,len(c['ds'][i]))) for i in live),len(adjacent[v]&after),v)
            i=min(remaining,key=cost);order.append(i);done.add(i);remaining.remove(i)
        yield 'greedy_interface',tuple(order)
def plan(c,deadline):
    candidates=[];valid=[]
    mode=c['t'].op
    for name,order in candidate_orders(c):
        for modekey,used,totals in itertools.product(('prefix','live'),(False,True),(False,True)):
            check(deadline)
            # Explicit proof obligations for future transitions and terminal
            # aggregate/domain restrictions. Reject unneeded registers too.
            ok=(used==c['perm'] and totals==bool(c['agg']))
            keep=interfaces(c,order,modekey);width=max((sum(math.log2(max(1,len(c['ds'][i]))) for i in ks) for ks in keep),default=0)
            estimate=(width,sum(len(k) for k in keep),modekey!='live',name!='source')
            item=dict(order_generator=name,order=list(order),interface=modekey,used_set=used,totals=totals,
                      reduction='max' if mode=='maximum' else 'min' if mode=='minimum' else 'sum',valid=ok,
                      peak_log2_domain=width)
            candidates.append(item)
            if ok:valid.append((estimate,len(candidates)-1))
    if not valid:raise Unsupported('no sufficient register interface')
    chosen=candidates[min(valid)[1]]
    return chosen,candidates
def check_program(c,pr):
    n=len(c['ds']);order=pr['order'];mode=c['t'].op
    if sorted(order)!=list(range(n)) or pr['interface'] not in ('prefix','live') or pr['used_set']!=c['perm'] or pr['totals']!=bool(c['agg']):raise ValueError('invalid interface')
    if pr['reduction']!=('max' if mode=='maximum' else 'min' if mode=='minimum' else 'sum'):raise ValueError('foreign reduction')
    keep=interfaces(c,order,pr['interface']);pos={i:j for j,i in enumerate(order)}
    for scope,_ in c['factors']:
        j=max(pos[i] for i in scope)
        if any(i!=order[j] and i not in keep[j-1] for i in scope):raise ValueError('future read omitted')
    return keep
def execute_projected_max(c,pr,keep,deadline):
    # Same scanned registers and max reducer, optimized binary encoding.
    # The local relations are complete projected forbidden supports.
    n=len(c['ds']);order=pr['order'];pos={i:j for j,i in enumerate(order)}
    ends=[[] for _ in order]
    for scope,allowed in c['factors']:
        expected=frozenset(v for v in itertools.product((0,1),repeat=len(scope)) if not all(v))
        if allowed!=expected:raise ValueError('non-conflict local table')
        j=max(pos[i] for i in scope);ends[j].append(sum(1<<i for i in scope if i!=order[j]))
    states={0:(0,0)};trans=0;layers=[]
    for j,i in enumerate(order):
        check(deadline);km=sum(1<<k for k in keep[j]);bit=1<<i;new={}
        for m,(v,w) in states.items():
            trans+=2
            if trans>TRANS_CAP:raise Unsupported('transition cap')
            if trans%4096==0:check(deadline)
            a=m&km;old=new.get(a)
            if old is None or v>old[0]:new[a]=(v,w)
            if not any(m&e==e for e in ends[j]):
                a=(m|bit)&km;old=new.get(a)
                if old is None or v+1>old[0]:new[a]=(v+1,w|bit)
        if len(new)>STATE_CAP:raise Unsupported('state cap')
        states=new;layers.append([i,len(states),len(keep[j])])
    value,mask=max(states.values(),key=lambda z:z[0]);t=c['t'];p=c['p']
    w=frozenset(x for i,x in enumerate(c['ground']) if mask>>i&1)
    ctx=dict(p,**{t.args[0].args[0]:w})
    if not T.fast(t.args[-1])(ctx) or T.fast(t.args[2])(ctx)!=value:raise ValueError('literal witness')
    return dict(value=value,witness=R.encode(w),layers=layers,transitions=trans)
def execute(c,pr,deadline):
    keep=check_program(c,pr);order=pr['order'];n=len(order);pos={i:j for j,i in enumerate(order)}
    mode=c['t'].op;opt=mode in ('maximum','minimum')
    if c['kind']=='projected' and mode=='maximum' and not c['agg']:return execute_projected_max(c,pr,keep,deadline)
    ends=[[] for _ in order]
    for scope,allowed in c['factors']:ends[max(pos[i] for i in scope)].append((scope,allowed))
    starts=tuple(a[2] for a in c['agg']);limits=tuple(a[1] for a in c['agg'])
    states={} if c['false'] or any(a>b for a,b in zip(starts,limits)) else {((),0,starts):(0,0) if opt else 1}
    before=();trans=0;layers=[];values=sorted(set(itertools.chain.from_iterable(c['ds']))) if c['perm'] else []
    vi={v:i for i,v in enumerate(values)}
    for j,coord in enumerate(order):
        check(deadline);d=c['ds'][coord];positions={i:k for k,i in enumerate((*before,coord))}
        local=[(tuple(positions[i] for i in scope),a) for scope,a in ends[j]]
        kpos=tuple(positions[i] for i in keep[j]);relevant=tuple(sorted({k for ps,_ in local for k in ps if k<len(before)}))
        choices={};new={}
        contrib={v:tuple(a[3][coord][v] for a in c['agg']) for v in d}
        for (old,used,totals),weight in states.items():
            rk=tuple(old[k] for k in relevant);ops=choices.get(rk)
            if ops is None:
                ops=[]
                for v in d:
                    row=(*old,v)
                    if all(tuple(row[k] for k in ps) in a for ps,a in local):ops.append((v,tuple(row[k] for k in kpos)))
                # Output state retains coordinates not used in a factor too;
                # cache only choices, never output coordinates.
                choices[rk]=[v for v,_ in ops];ops=choices[rk]
            for v in ops:
                trans+=1
                if trans>TRANS_CAP:raise Unsupported('transition cap')
                if trans%4096==0:check(deadline)
                bit=1<<vi[v] if c['perm'] else 0
                if used&bit:continue
                sums=tuple(a+b for a,b in zip(totals,contrib[v])) if c['agg'] else ()
                if any(a>b for a,b in zip(sums,limits)):continue
                row=(*old,v);key=(tuple(row[k] for k in kpos),used|bit,sums)
                if opt:
                    candidate=(weight[0]+c['score'][coord][v],weight[1]|((1<<coord) if v else 0));prev=new.get(key)
                    if prev is None or (candidate[0]>prev[0] if mode=='maximum' else candidate[0]<prev[0]):new[key]=candidate
                else:new[key]=new.get(key,0)+weight
        if len(new)>STATE_CAP:raise Unsupported('state cap')
        states=new;before=keep[j];layers.append([coord,len(states),len(before)])
    valid=[v for (_,_,ts),v in states.items() if all(o!='eq' or a==l for a,(o,l,_,_) in zip(ts,c['agg']))]
    witness=None;t=c['t'];p=c['p']
    if opt:
        if not valid:raise Unsupported('infeasible optimisation')
        value,mask=(max if mode=='maximum' else min)(valid,key=lambda z:z[0])
        w=frozenset(v for i,v in enumerate(c['ground']) if mask>>i&1);ctx=dict(p,**{t.args[0].args[0]:w})
        if not T.fast(t.args[-1])(ctx) or T.fast(t.args[2])(ctx)!=value:raise ValueError('literal optimum witness')
        k=t.args[1].args[1]
        if not(k.op=='const' and k.args[0] is None) and len(w)!=F.static(k,p):raise ValueError('witness cardinality')
        witness=R.encode(w)
    else:
        count=sum(valid)
        if not 0<=count<=c['total']:raise ValueError('count out of range')
        value=count if mode=='count' else count>0 if mode=='exists' else count==c['total']
    return dict(value=value,witness=witness,layers=layers,transitions=trans)
def compose(d,deadline=float('inf')):
    c=compile_problem(d,deadline);pr,trials=plan(c,deadline);z=execute(c,pr,deadline)
    return dict(kind='synthesized_state_program_v1',descriptor=d,compiler=c['kind'],program=pr,trials=trials,dependencies=c['dependencies'],**z)
def verify(cert,deadline=float('inf')):
    # Replay both synthesis and execution. check_program checks structural
    # sufficiency before execution; exhaustive external cross-checks separate.
    if compose(cert['descriptor'],deadline)!=cert:raise ValueError('state program replay mismatch')
    return cert['value']

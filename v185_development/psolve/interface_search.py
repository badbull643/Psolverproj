"""V180 finite automatic cut-interface discovery, exact fiber obstructions.

An interface maps source rows to a tuple of computed typed values. We prove
whether an arbitrary Boolean predicate on its finite image can be a strict
intermediate, then search for an actual typed separator and expand it back
to the original inputs. No task-specific operations, target bodies or
allowed-input interface are provided. No claim outside supplied rows.
"""
import collections,itertools,json,math,time
from pathlib import Path
from . import growth as G, goal_search as S
MODES=('v179-reference','direct','raw-subsets','enumeration','witness')
FEATURE_CAP=96
FEATURE_TRIAL_CAP=1200
FEATURE_COST=2
MAX_DIM=4
MAX_SEPARATOR_ATTEMPTS=3
PLAN_DIVISOR=2

class PlanStop(Exception):pass
class Meter:
    def __init__(self,cap,deadline):
        self.cap=cap;self.deadline=deadline;self.paid=0
        self.count=collections.Counter();self.limit=cap
    def charge(self,kind,n=1):
        G.check_time(self.deadline)
        if self.paid+n>self.cap:raise G.SearchStop('paid cap')
        if self.paid+n>self.limit:raise PlanStop()
        self.paid+=n;self.count[kind]+=n

def cut_task(task):
    if task.get('kind')!='auto_cut' or set(task)!={'kind','inputs','antecedent','alternative','conclusion'}:
        raise G.Invalid('auto_cut expects literal inputs and A/B/C only')
    return dict(task,kind='cut',output='bool')

def problem(task):
    t=cut_task(task)
    types,rows=G.rows_of(t);_,_,obs=G.make_check(t,types,rows)
    return t,types,rows,obs

def global_obstruction(obs,m=None):
    a,b,c=obs
    for i,(x,y,z) in enumerate(zip(a,b,c)):
        if m:m.charge('global_row')
        if y and not z:return dict(kind='alternative_violation',row=i)
        if x and not z:return dict(kind='antecedent_violation',row=i)
    gap=sum(z and not x for x,z in zip(a,c))
    if gap<2:return dict(kind='strict_gap',gap=gap)
    return None

def partition(columns,obs,m=None):
    """Exact feasibility of a strict Boolean cut on this fiber partition.
    Assumes no global obstruction. No representative row is substituted for
    another: labels and strictness flags are aggregated over entire fibers.
    """
    a,_,c=obs
    groups={}
    for i,(x,z) in enumerate(zip(a,c)):
        if m:m.charge('partition_row')
        key=tuple(col[i] for col in columns)
        g=groups.setdefault(key,dict(a=0,bad=0,mid=0,ai=None,bi=None))
        if x:g['a']+=1;g['ai']=i
        if not z:g['bad']+=1;g['bi']=i
        if z and not x:g['mid']+=1
    # Mandatory and forbidden fibers may overlap when information is lost.
    collisions=0;witness=None;ext=False;restrict=False;optional=0
    for g in groups.values():
        if m:m.charge('fiber_scan')
        collisions+=g['a']*g['bad']
        if g['a'] and g['bad'] and witness is None:witness=[g['ai'],g['bi']]
        if g['a'] and g['mid']:ext=True
        if g['bad'] and g['mid']:restrict=True
        if not g['a'] and not g['bad']:optional+=1
    need=int(not ext)+int(not restrict)
    deficit=max(0,need-optional)
    status='collision' if collisions else 'strict_impossible' if deficit else 'feasible'
    facts=dict(status=status,fibers=len(groups),collision_pairs=collisions,
               witness=witness,mandatory_extension=ext,forbidden_restriction=restrict,
               optional_fibers=optional,strict_deficit=deficit)
    return facts,groups

def columns_of(features,rows):
    vs=tuple(tuple(row[i] for row in rows) for i in range(len(rows[0])))
    return [G.vector_eval(e,vs,len(rows)) for e in features]

def pool_of(types,rows,m):
    """Fair bounded typed enumeration of reusable feature expressions."""
    n=len(rows);reg=collections.defaultdict(list);seen={t:set() for t in G.TYPE}
    pool=[]
    def add(t,e,v,k,raw=False):
        if v in seen[t]:return
        seen[t].add(v);reg[t,k].append((e,v))
        if raw or len(set(v))>1:
            pool.append(dict(type=t,expression=e,column=v,cost=k,classes=len(set(v)),raw=raw))
    for i,t in enumerate(types):
        m.charge('feature_trial')
        add(t,('arg',i),tuple(row[i] for row in rows),0,True)
    for t,v in [('int',0),('int',1),('int',-1),('bool',False),('bool',True)]:
        m.charge('feature_trial');add(t,('const',t,v),(v,)*n,0)
    def candidates(name,ins,k):
        for ks in G.comps(k-1,len(ins)):
            pools=[reg[t,c] for t,c in zip(ins,ks)]
            if all(pools):
                for args in itertools.product(*pools):
                    es=tuple(a[0] for a in args)
                    if name in G.COMMUTATIVE and G.canon(es[0])>G.canon(es[1]):continue
                    yield es,tuple(a[1] for a in args)
    for k in range(1,FEATURE_COST+1):
        streams=collections.deque((name,out,candidates(name,ins,k)) for name,(ins,out) in G.PRIMITIVES.items())
        while streams and len(pool)<FEATURE_CAP and m.count['feature_trial']<FEATURE_TRIAL_CAP:
            name,out,stream=streams.popleft()
            item=next(stream,None)
            if item is None:continue
            streams.append((name,out,stream))
            es,vs=item
            m.charge('feature_trial')
            m.count['feature_primitive_rows']+=n
            add(out,('op',name,*es),G.vector_op(name,vs),k)
        if len(pool)>=FEATURE_CAP or m.count['feature_trial']>=FEATURE_TRIAL_CAP:break
    return pool

def raw_pool(types,rows,m):
    pool=[]
    for i,t in enumerate(types):
        m.charge('feature_trial')
        v=tuple(r[i] for r in rows)
        pool.append(dict(type=t,expression=('arg',i),column=v,cost=0,classes=len(set(v)),raw=True))
    return pool

def plug(e,features):
    if e[0]=='arg':return features[e[1]]
    if e[0]=='const':return e
    if e[0]!='op':raise G.Invalid('unexpected call')
    return (e[0],e[1],*(plug(x,features) for x in e[2:]))

def make_cert(task,types,rows,obs,features,separator):
    ft=tuple(G.infer(e,types,{}) for e in features)
    expanded=plug(separator,features)
    facts,_=partition(columns_of(features,rows),obs)
    cert=dict(kind='v180_cut',task_digest=G.digest(task),features=features,
              feature_types=ft,interface=facts,separator=separator,expansion=expanded,
              feature_cost=sum(G.cost(e) for e in features),separator_cost=G.cost(separator),
              expanded_cost=G.cost(expanded),rows=len(rows))
    verify(task,cert)
    return cert

def verify(task,cert):
    t,types,rows,obs=problem(task)
    if cert['task_digest']!=G.digest(task):raise G.Invalid('foreign certificate')
    bad=global_obstruction(obs)
    if cert['kind']=='v180_global_obstruction':
        if bad is None or cert['obstruction']!=bad:raise G.Invalid('wrong global obstruction')
        return dict(obstruction=bad,rows=len(rows))
    if cert['kind']!='v180_cut' or bad:raise G.Invalid('invalid cut')
    f=tuple(G.decode_data(x) for x in cert['features']);q=G.decode_data(cert['separator'])
    if not 1<=len(f)<=MAX_DIM:raise G.Invalid('feature count')
    ft=tuple(G.infer(e,types,{}) for e in f)
    expanded=plug(q,f)
    if G.infer(q,ft,{})!='bool' or G.infer(expanded,types,{})!='bool':raise G.Invalid('cut type')
    if tuple(cert['feature_types'])!=ft or G.decode_data(cert['expansion'])!=expanded or G.count_nodes(expanded)>G.MAX_EXPANSION:raise G.Invalid('transport binding')
    facts,_=partition(columns_of(f,rows),obs)
    if facts!=cert['interface'] or facts['status']!='feasible':raise G.Invalid('interface facts')
    if (cert['feature_cost'],cert['separator_cost'],cert['expanded_cost'],cert['rows'])!=(sum(G.cost(e) for e in f),G.cost(q),G.cost(expanded),len(rows)):
        raise G.Invalid('cost accounting')
    fn=G.T.fast(G.as_term(expanded,tuple(G.T.var('x'+str(i)) for i in range(len(types)))))
    vals=tuple(fn(G.env_of(row)) for row in rows)
    _,accepts,_=G.make_check(t,types,rows)
    if not all(type(v) is bool for v in vals) or not accepts(vals):raise G.Invalid('transported cut failed')
    return dict(rows=len(rows),both_implications=True,strict=True,fibers=facts['fibers'])

def solve(task,mode,budget=6,cap=30000,max_cost=5):
    if mode not in MODES:raise G.Invalid('V180 mode')
    start=time.monotonic();m=Meter(cap,start+budget)
    t,types,rows,obs=problem(task);n=len(rows)
    trace=[];skips=[];pool=[];selected=[];attempts=[];cert=None
    reason='unresolved';planning_stop=None
    # Direct unchanged V179 ordering control, no new global certificates.
    if mode=='v179-reference':
        c,s=S.search_expression(t,{},m.deadline,cap,max_cost,'ordered')
        m.paid=s['paid_trials'];m.count['reference_trials']=m.paid
        attempts=[dict(indices=list(range(len(types))),stats=s)]
        if c:cert=make_cert(task,types,rows,obs,tuple(('arg',i) for i in range(len(types))),G.decode_data(c['program']))
        reason=s['reason']
    else:
        try:
            bad=global_obstruction(obs,m)
            if bad:
                cert=dict(kind='v180_global_obstruction',task_digest=G.digest(task),obstruction=bad)
                reason='certified global obstruction'
            else:
                # Keep at least half of the original paid allowance for actual synthesis.
                m.limit=cap if mode=='direct' else cap//PLAN_DIVISOR
                feasible=[]
                def inspect(ids):
                    f,g=partition([pool[i]['column'] for i in ids],obs,m)
                    trace.append(dict(indices=list(ids),facts=f))
                    return f
                def rank(ids,f):
                    return (f['fibers'],sum(pool[i]['cost'] for i in ids),len(ids),tuple(ids))
                def badrank(ids,f):
                    return (f['collision_pairs'],f['strict_deficit'],*rank(ids,f))
                def consider(ids,f):
                    if f['status']=='feasible':feasible.append((rank(ids,f),ids))
                try:
                    if mode in ('direct','raw-subsets'):
                        pool=raw_pool(types,rows,m)
                        sizes=[len(pool)] if mode=='direct' else range(0,len(pool)+1)
                        for size in sizes:
                            for ids in itertools.combinations(range(len(pool)),size):
                                consider(ids,inspect(ids))
                    else:
                        pool=pool_of(types,rows,m)
                        current=()
                        facts=inspect(current);consider(current,facts)
                        for _ in range(MAX_DIM):
                            if feasible:break
                            invalid=[]
                            # Same ordering in both arms. Witness skips only
                            # one-step infeasible extensions; not global pruning.
                            order=sorted(range(len(pool)),key=lambda i:(pool[i]['classes'],pool[i]['cost'],i))
                            for i in order:
                                if i in current:continue
                                if mode=='witness' and facts['witness'] is not None:
                                    m.charge('witness_test')
                                    a,b=facts['witness']
                                    if pool[i]['column'][a]==pool[i]['column'][b]:
                                        skips.append(dict(parent=list(current),candidate=i,witness=[a,b]))
                                        continue
                                ids=tuple(sorted((*current,i)))
                                f=inspect(ids);consider(ids,f)
                                if f['status']!='feasible':invalid.append((badrank(ids,f),ids,f))
                            if feasible or not invalid:break
                            _,current,facts=min(invalid,key=lambda x:x[0])
                except (PlanStop,G.SearchStop) as e:
                    planning_stop=str(e) or 'planning cap'
                m.limit=cap
                selected=[list(x[1]) for x in sorted(feasible,key=lambda x:x[0])[:MAX_SEPARATOR_ATTEMPTS]]
                if not selected:reason='no feasible inspected interface'
                else:
                    for k,ids in enumerate(selected):
                        if m.paid>=cap or time.monotonic()>=m.deadline:break
                        features=tuple(pool[i]['expression'] for i in ids)
                        ft=tuple(pool[i]['type'] for i in ids)
                        facts,groups=partition([pool[i]['column'] for i in ids],obs,m)
                        keys=tuple(groups)
                        flags=tuple(groups.values())
                        def point(i,v):
                            g=flags[i];return (not g['a'] or v) and (not g['bad'] or not v)
                        def strict(v):
                            return any(x and g['mid'] for x,g in zip(v,flags)) and any(not x and g['mid'] for x,g in zip(v,flags))
                        allowance=max(1,(cap-m.paid)//(len(selected)-k))
                        q,s=S.search_expression(None,{},m.deadline,allowance,max_cost,'ordered',
                                                row_context=(ft,keys,point,strict))
                        m.paid+=s['paid_trials'];m.count['separator_trials']+=s['paid_trials']
                        attempts.append(dict(indices=ids,stats=s))
                        reason=s['reason']
                        if q:
                            cert=make_cert(task,types,rows,obs,features,q);reason='certified cut';break
        except G.SearchStop as e:reason=str(e)
    evidence=verify(task,cert) if cert else None
    status='certified_cut' if cert and cert['kind']=='v180_cut' else 'certified_obstruction' if cert else 'unresolved'
    # Pool values are reconstructible from expressions; don't trust cached signatures.
    return dict(kind='v180_interface_experiment',task_digest=G.digest(task),mode=mode,status=status,
                certificate=cert,verification=evidence,reason=reason,budget=budget,cap=cap,
                paid=m.paid,counts=dict(m.count),planning_stop=planning_stop,
                feature_pool=[{k:v for k,v in f.items() if k!='column'} for f in pool],
                trace=trace,witness_skips=skips,selected=selected,separator_attempts=attempts,
                elapsed=time.monotonic()-start)

def solve_contract(path,budget,mode,trial_cap=30000,max_cost=5):
    task=json.loads(Path(path).read_text());result=solve(task,mode,budget,trial_cap,max_cost)
    result['input_sha256']=G.hashlib.sha256(Path(path).read_bytes()).hexdigest()
    return result,'V180 '+mode+' '+result['status']

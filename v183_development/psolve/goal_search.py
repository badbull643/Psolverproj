"""V179: finite, typed, contract-directed root search.

All semantics, certificates, primitives and promotion are inherited from V178.
A root production induces a relation on child values, obtained by composing
its evaluator with the literal contract. Project this relation over the
*current* operand pools on selected rows. Unsupported values cannot occur in
a satisfying application of that production to those pools. This is a
necessary filter, not a proof of global impossibility.
"""
import collections
import itertools
import json
import math
import time
from pathlib import Path
from . import growth as G

MODES = ('v179-fixed', 'v179-name', 'global', 'ordered', 'obligation')
PROJECTION_PRODUCT = 128
PROBE_ROWS = 3
PROBE_FRACTION = 2  # at most half of the allocated trial cap reserved for probes
PROJECTION_FRACTION = 2  # at most half of a group's probe allowance
MIN_PRODUCT = 16

class ProbeStop(Exception):
    pass

class Meter:
    def __init__(self, cap, deadline):
        self.cap, self.deadline = cap, deadline
        self.count = collections.Counter()
        self.paid = 0
        self.primitive_rows = 0
        self.contract_rows = 0
        self.local_end = None
    def charge(self, kind, n=1):
        if self.paid+n > self.cap:
            raise G.SearchStop('paid trial cap')
        if self.local_end is not None and self.paid+n > self.local_end:
            raise ProbeStop()
        G.check_time(self.deadline)
        self.paid += n
        self.count[kind] += n

def point_predicate(task, rows, obs, meter):
    if task['kind'] == 'cut':
        a,b,c = obs
        def test(i,v):
            meter.contract_rows += 1
            return (not a[i] or v) and (not (v or b[i]) or c[i])
        return test
    fn = G.finite_bool(G.R.decode(task['condition']),
                       ['x'+str(i) for i in range(len(task['inputs']))]+['result'])
    envs = [G.env_of(row) for row in rows]
    def test(i,v):
        meter.contract_rows += 1
        r = fn(dict(envs[i], result=v))
        if type(r) is not bool:
            raise G.Invalid('non-Boolean contract')
        return r
    return test

def necessary_support(values, apply, accepts, charge):
    """Exact marginal supports of a finite relation over supplied domains."""
    support = [set() for _ in values]
    for args in itertools.product(*values):
        charge()
        if accepts(apply(args)):
            for s,v in zip(support,args):
                s.add(v)
    return support

def filter_pools(pools, nrows, apply, point, meter, max_spend):
    """Project onto each operand, preserving all possible satisfying tuples.

    The domain of each operand at a row is the image of that operand pool
    on that row. Cross-row consistency is deliberately relaxed. A complete
    projection may remove a candidate, but unfinished projections cannot.
    """
    if math.prod(map(len,pools)) < MIN_PRODUCT:
        return pools
    end = min(meter.paid+max_spend, meter.local_end)
    current = list(pools)
    indices = sorted(set(i*(nrows-1)//max(1,PROBE_ROWS-1)
                         for i in range(PROBE_ROWS)))
    for i in indices:
        # Pay for every candidate scanned, including the domain construction.
        if not all(current) or meter.paid+2*sum(map(len,current)) >= end:
            break
        domain = []
        for pool in current:
            vals = set()
            for _,v in pool:
                meter.charge('projection_scan')
                vals.add(v[i])
            domain.append(sorted(vals,key=repr))
        size = math.prod(map(len,domain))
        if size > PROJECTION_PRODUCT or meter.paid+size+sum(map(len,current)) > end:
            continue
        support = necessary_support(domain, lambda a:apply(tuple((x,) for x in a),1)[0],
                                    lambda v:point(i,v),lambda:meter.charge('projection_tuple'))
        new = []
        for s,pool in zip(support,current):
            kept = []
            for e,v in pool:
                meter.charge('projection_scan')
                if v[i] in s:
                    kept.append((e,v))
                else:
                    meter.count['operand_rejections'] += 1
            new.append(kept)
        current = new
        meter.count['completed_projections'] += 1
        if not all(current):
            meter.count['empty_support_groups'] += 1
            break
    return current

def search_expression(task, active, deadline, trial_cap=30000, max_cost=5, policy='global', *, row_context=None):
    # V180 internal interface only: exact quotient rows may be correlated.
    # The old task path is unchanged. External input cannot supply callbacks.
    if row_context is None:
        types,rows=G.rows_of(task)
        out,accepts,obs=G.make_check(task,types,rows)
        allowed=task.get('allowed_inputs',list(range(len(types))))
    else:
        types,rows,local,strict=row_context
        out,obs='bool',None
        allowed=list(range(len(types)))
    n=len(rows)
    if type(allowed) is not list or not allowed or len(set(allowed))!=len(allowed) or any(type(i) is not int or not 0<=i<len(types) for i in allowed):
        raise G.Invalid('allowed input interface')
    m=Meter(trial_cap,deadline)
    if row_context is None:
        point=point_predicate(task,rows,obs,m)
    else:
        def point(i,v):
            m.contract_rows+=1
            return local(i,v)
    reg=collections.defaultdict(list)
    seen={t:set() for t in G.TYPE}
    rules=[('call',name,tuple(d['inputs']),d['output']) for name,d in active.items()]+[('op',name,*sig) for name,sig in G.PRIMITIVES.items()]
    flat={name:G.decode_data(d['expansion']) for name,d in active.items()}
    weights={name:G.cost(e) for name,e in flat.items()}
    hit=None
    depth=0
    per_cost=collections.Counter()
    probed=set()
    def check(v):
        # The literal row tests are also used in support projection. Whole
        # contract replay keeps the inherited checker, including strict cuts.
        for i,x in enumerate(v):
            if not point(i,x):
                return False
        if row_context is not None:
            return strict(v)
        if obs is not None:
            # Both local implications passed. Strictness is global.
            return any(y and not a for a,y in zip(obs[0],v)) and any(c and not y for c,y in zip(obs[2],v))
        return True
    def add(t,e,v,k):
        nonlocal hit
        if v in seen[t]:
            return
        seen[t].add(v)
        reg[t,k].append((e,v))
        if t==out and check(v):
            hit=e
            raise G.SearchStop('found')
    def apply(rule,vs,nr):
        kind,name,_,_=rule
        m.primitive_rows += nr*(weights[name] if kind=='call' else 1)
        if kind=='call':
            return G.vector_eval(flat[name],vs,nr)
        return G.vector_op(name,vs)
    def candidate(rule,args,k,probe=False):
        nonlocal hit
        kind,name,ins,t=rule
        es=tuple(a[0] for a in args)
        if kind=='op' and name in G.COMMUTATIVE and G.canon(es[0])>G.canon(es[1]):
            return
        m.charge('probe_candidate' if probe else 'forward_candidate')
        per_cost[k]+=1
        if kind=='call':
            m.count['call_trials']+=1
        vals=apply(rule,tuple(a[1] for a in args),n)
        e=(kind,name,*es)
        if probe:
            # Do not put speculative high-cost candidates into the register;
            # the normal cost-layer pass is still available.
            if vals not in seen[t] and check(vals):
                hit=e
                raise G.SearchStop('found')
        else:
            add(t,e,vals,k)
    def probe(completed):
        # Root output is demanded by contract. Every compatible production
        # receives a bounded share; lower-cost groups first. A child may have
        # any already materialized cost, so the goal can jump ahead of the
        # next full forward layer.
        jobs=[]
        for ri,rule in enumerate(rules):
            _,_,ins,t=rule
            if t!=out:
                continue
            for k in range(completed+1,max_cost+1):
                for ks in G.comps(k-1,len(ins)):
                    if max(ks,default=0)>completed or (ri,ks) in probed:
                        continue
                    pools=[reg[ty,c] for ty,c in zip(ins,ks)]
                    if not all(pools):
                        continue
                    jobs.append((k,math.prod(map(len,pools)),ri,ks,pools))
        jobs.sort(key=lambda x:(x[0],x[1],x[2],x[3]))
        if not jobs:
            return
        allot=min(max(0,m.cap-m.paid),max(1,trial_cap//(PROBE_FRACTION*max_cost)))
        left=allot
        for ji,(k,_,ri,ks,pools) in enumerate(jobs):
            if not left:
                break
            # Bounded equal group share; unused allowance passes onward.
            limit=max(1,left//(len(jobs)-ji))
            old=m.paid
            m.local_end=old+limit
            rule=rules[ri]
            probed.add((ri,ks))
            m.count['probe_groups']+=1
            try:
                if policy=='obligation':
                    pools=filter_pools(pools,n,lambda vs,nr:apply(rule,vs,nr),point,m,limit//PROJECTION_FRACTION)
                for args in itertools.product(*pools):
                    candidate(rule,args,k,True)
            except ProbeStop:
                m.count['truncated_probe_groups']+=1
            finally:
                m.local_end=None
                left-=m.paid-old
    try:
        for i in allowed:
            m.charge('forward_candidate')
            per_cost[0]+=1
            add(types[i],('arg',i),tuple(row[i] for row in rows),0)
        for t,v in [('int',0),('int',1),('int',-1),('bool',False),('bool',True)]:
            m.charge('forward_candidate')
            per_cost[0]+=1
            add(t,('const',t,v),(v,)*n,0)
        for depth in range(1,max_cost+1):
            if policy!='global':
                probe(depth-1)
            for rule in rules:
                _,_,ins,t=rule
                for ks in G.comps(depth-1,len(ins)):
                    pools=[reg[ty,k] for ty,k in zip(ins,ks)]
                    if not all(pools):
                        continue
                    for args in itertools.product(*pools):
                        candidate(rule,args,depth)
        reason='cost limit'
    except G.SearchStop as e:
        reason=str(e)
    stats=dict(reason=reason,paid_trials=m.paid,trial_cap=trial_cap,
               trials=m.count['forward_candidate']+m.count['probe_candidate'],
               **dict(m.count),primitive_row_evaluations=m.primitive_rows,
               contract_row_checks=m.contract_rows,depth=depth,per_cost=dict(per_cost),
               registers=sum(map(len,seen.values())),production_count=len(rules))
    if hit is None:
        return None,stats
    if row_context is not None:
        return hit,stats
    expansion=G.expanded(hit,active)
    cert=dict(kind='finite_construction_v178',task_digest=G.digest(task),task=task,
              program=hit,expansion=expansion,grammar_cost=G.cost(hit),
              elementary_cost=G.cost(expansion),definitions=list(active.values()),rows=n,
              used_names=sorted({u[1] for u in G.walk_expr(hit) if u[0]=='call'}))
    G.verify_expression(cert)
    return cert,stats

def solve_contract(path,budget,mode,catalogue_path,trial_cap=30000,max_cost=5):
    if mode not in MODES:
        raise G.Invalid('V179 grammar mode')
    start=time.monotonic()
    task=json.loads(Path(path).read_text())
    data=G.load_catalogue(catalogue_path)
    before=G.digest(data)
    defs,proofs=G.validate_catalogue(data)
    active=mode not in ('v179-fixed','v179-name')
    defs,proofs=(defs,proofs) if active else ({},{})
    if task['kind']=='proof':
        cert,stats=G.proof_search(task,proofs,start+budget)
        verification=G.verify_proof(cert) if cert else None
        new=G.promote_proof(cert,data) if cert and mode!='v179-fixed' else []
    else:
        cert,stats=search_expression(task,defs,start+budget,trial_cap,max_cost,
                                     mode if mode in ('ordered','obligation') else 'global')
        verification=G.verify_expression(cert) if cert else None
        new=G.promote_expression(cert,data) if cert and mode!='v179-fixed' else []
    if mode!='v179-fixed':
        G.save_catalogue(catalogue_path,data)
    result=dict(kind='grammar_experiment_v179',input_sha256=G.hashlib.sha256(Path(path).read_bytes()).hexdigest(),
        task_digest=G.digest(task),grammar_mode=mode,status='certified' if cert else 'unresolved',
        certificate=cert,verification=verification,stats=stats,before_catalogue=before,
        after_catalogue=G.digest(data),active_definitions=list(defs),active_procedures=list(proofs),
        new_definitions=new,elapsed_seconds=time.monotonic()-start,budget=budget,trial_cap=trial_cap,max_cost=max_cost)
    return result,'V179 '+mode+' '+task['kind']+' '+result['status']

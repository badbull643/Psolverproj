"""V133: finite learned context routing over checked agenda strategies.

The profile is data, not proof authority. A reduced first attempt must fall
back even after an exhaustive negative; the fallback uses the original
grammar and a reserved share of all four search caps. No attempt adds
assumptions to another. A full-grammar bounded failure is not a refutation.
"""
from dataclasses import dataclass,asdict,replace
from functools import lru_cache
from collections import defaultdict
from hashlib import sha256
import json
from . import agenda as A,definitions as D,terms as T,reasoning as R,obligations as O,proofopt as P,spaces as S,procedures as V
canonical=D.canonical
MODES=('full','lean','leaf','direct','macro')
FEATURES=('global','goal','roots','context','support')
CAPS=('trials','states','nodes','leaf_trials')
FRACTION=4
DEFAULT_LIMITS=A.Limits(solutions=1,states=256,trials=1024,leaf_trials=128)

@dataclass(frozen=True,eq=False)
class Task:
    name:str
    context:object
    targets:tuple
    positive:bool=True
    available:tuple|None=None
    def __post_init__(self):
        self.context.validate()
        if type(self.name) is not str or not self.name or type(self.positive) is not bool or type(self.targets) is not tuple or not 1<=len(self.targets)<=8 or any(not isinstance(t,T.Node) or A.metas(t) for t in self.targets):raise ValueError('invalid strategy task')
        n=len(self.context.assumptions)
        if self.available is not None and (type(self.available) is not tuple or len(set(self.available))!=len(self.available) or any(not V.index(i,n) for i in self.available)):raise ValueError('invalid available roots')
    def to_data(self):return dict(name=self.name,context=self.context.to_data(),targets=R.encode(self.targets),positive=self.positive,available=None if self.available is None else list(self.available))
    @classmethod
    def from_data(cls,d):
        x=cls(d['name'],O.context_from_data(d['context']),R.decode(d['targets']),d['positive'],None if d['available'] is None else tuple(d['available']))
        if canonical(x.to_data())!=canonical(d):raise ValueError('noncanonical strategy task')
        return x
    def key(self):
        return canonical((self.context.to_data(),R.encode(self.targets),sorted(self.available) if self.available is not None else list(range(len(self.context.assumptions)))))

def partitions(*parts):
    names=set();keys=set()
    for part in parts:
        if type(part) is not tuple or not 1<=len(part)<=48:raise ValueError('invalid task partition')
        for t in part:
            if t.name in names or t.key() in keys:raise ValueError('strategy partition overlap')
            names.add(t.name);keys.add(t.key())

def grammar_key(g):
    # Agenda-relevant capabilities only; goal-local request injection is not
    # a library change. Retain definition order and all body certificates.
    return sha256(canonical(dict(rules=g.rules,procedures=[p.to_data() for p in g.procedures],
        definitions=[d.to_data() for d in g.definitions],plan_direct=g.plan_direct,agenda=g.agenda,dispatch=g.context_dispatch)).encode()).hexdigest()

def key(task,feature):
    if feature not in FEATURES:raise ValueError('unknown contextual feature')
    roots=task.context.assumptions if task.available is None else tuple(task.context.assumptions[i] for i in task.available)
    target=tuple((t.op,tuple(a.op if isinstance(a,T.Node) else type(a).__name__ for a in t.args)) for t in task.targets)
    root_tags=tuple(sorted({r.op for r in roots}))
    visible=tuple(any(R.same(t,r) for r in roots) for t in task.targets)
    # No names, display labels, numeric values, task IDs or truth labels.
    # Exact visible-root equality is an available-context relation.
    if feature=='global':v=()
    elif feature=='goal':v=target
    elif feature=='roots':v=root_tags
    elif feature=='context':v=(target,root_tags)
    else:v=(target,root_tags,visible,min(len(roots),4))
    return canonical(v)

def make_policy(g,optional,feature='global',default='full',routes=()):
    p=dict(kind='agenda_context_policy_v1',grammar_key=grammar_key(g),optional=sorted(optional),feature=feature,default=default,routes=[list(r) for r in sorted(routes)],first_fraction=FRACTION)
    validate_policy(g,canonical(p));return p

def validate_policy(g,data):
    p=json.loads(data)
    if set(p)!=set(('kind','grammar_key','optional','feature','default','routes','first_fraction')) or p['kind']!='agenda_context_policy_v1' or p['grammar_key']!=grammar_key(g):raise ValueError('foreign strategy policy')
    if not g.agenda or not g.context_dispatch or p['feature'] not in FEATURES or p['default'] not in MODES or type(p['first_fraction']) is not int or p['first_fraction']!=FRACTION:raise ValueError('invalid strategy policy')
    if type(p['optional']) is not list or any(type(x) is not str for x in p['optional']) or p['optional']!=sorted(set(p['optional'])) or not set(p['optional'])<={q.name for q in g.definitions}:raise ValueError('unknown optional definition')
    routes=p['routes']
    if type(routes) is not list or len(routes)>48 or any(type(r) is not list or len(r)!=2 or type(r[0]) is not str or r[1] not in MODES for r in routes):raise ValueError('invalid policy routes')
    if routes!=sorted(routes) or len({r[0] for r in routes})!=len(routes) or (p['feature']=='global' and routes) or any(r[1]==p['default'] for r in routes):raise ValueError('noncanonical policy routes')
    if canonical(p)!=data:raise ValueError('noncanonical policy')
    return p

def choose(task,policy):
    k=key(task,policy['feature']);routes=dict(policy['routes'])
    return routes.get(k,policy['default']),k,k in routes

def stage_grammar(g,mode,optional):
    g=replace(g,adaptive_policy='')
    if mode=='lean':g=replace(g,action_guidance='',definitions=tuple(d for d in g.definitions if d.name not in optional))
    elif mode=='leaf':g=replace(g,action_guidance='',definitions=(),procedures=(),plan_direct=False)
    elif mode=='direct':g=replace(g,action_guidance='',definitions=(),procedures=(),rules=())
    elif mode not in ('full','macro'):raise ValueError('unknown strategy')
    return g,'actions' if mode=='macro' else 'primitive'

def schedule(mode,limits):
    if limits.solutions!=1:raise ValueError('adaptive strategy is first-witness only')
    if mode=='full' or any(getattr(limits,k)<2 for k in CAPS):return (('full',limits),)
    first={k:max(1,getattr(limits,k)//FRACTION) for k in CAPS}
    rest={k:getattr(limits,k)-first[k] for k in CAPS}
    return ((mode,replace(limits,**first)),('full',replace(limits,**rest)))

def remaining(limits,pilot):
    """Reclaim unused pilot capacity, charging both unification counters
    against the common per-attempt trial cap (maximum, not sum).
    """
    m=charges([pilot]);used=dict(trials=max(m["trials"],m["guard_trials"]),states=m["generated"],nodes=m["archive_nodes"],leaf_trials=m["leaf_trials"])
    rest={k:getattr(limits,k)-used[k] for k in CAPS}
    if any(v<1 for v in rest.values()):raise ValueError("pilot exhausted reserved fallback")
    return replace(limits,**rest)

def charges(attempts):
    ss=[a['report']['stats'] for a in attempts]
    return dict(trials=sum(s['trials'] for s in ss),leaf_trials=sum(s['leaf_trials'] for s in ss),guard_trials=sum(s.get('dispatch',{}).get('guard_trials',0) for s in ss),
        expanded=sum(s['expanded'] for s in ss),generated=sum(s['generated'] for s in ss),
        index_work=sum(sum(s.get('dispatch',{}).get(k,0) for k in ('index_lookups','indexed_features','closure_checks')) for s in ss),
        archive_nodes=sum(len(a['report']['archive']['steps']) for a in attempts),attempts=len(attempts))

def attempt_descriptor(task,g,mode,optional,limits):
    h,priority=stage_grammar(g,mode,optional)
    return A.descriptor(task.context,task.targets,h,limits,task.available,priority)

def run_mode(task,g,mode,optional,limits=DEFAULT_LIMITS):
    attempts=[]
    for action,lim in schedule(mode,limits):
        if attempts:lim=remaining(limits,attempts[0])
        d=attempt_descriptor(task,g,action,optional,lim);r=A.select(d)
        attempts.append(dict(mode=action,descriptor=d,report=r))
        if r['bundle'] is not None:break
    r=attempts[-1]['report']
    return dict(task=task.to_data(),preferred=mode,envelope=asdict(limits),attempts=attempts,resources=charges(attempts),status=r['status'],bundle=r['bundle'])

def run(task,g,policy,limits=DEFAULT_LIMITS):
    p=validate_policy(g,canonical(policy));mode,k,matched=choose(task,p)
    return dict(run_mode(task,g,mode,p['optional'],limits),feature=p['feature'],feature_key=k,explicit_route=matched)

def verify_mode(task,g,mode,optional,limits,report,reproduce=False):
    if report['task']!=task.to_data() or report['preferred']!=mode or report['envelope']!=asdict(limits):raise ValueError('wrong strategy task')
    stages=schedule(mode,limits);attempts=report['attempts']
    if not 1<=len(attempts)<=len(stages):raise ValueError('invalid attempt enumeration')
    for i,(row,(action,lim)) in enumerate(zip(attempts,stages)):
        if i:lim=remaining(limits,attempts[0])
        d=attempt_descriptor(task,g,action,optional,lim)
        if row['mode']!=action or row['descriptor']!=d or not A.verify_report(d,row['report']):raise ValueError('invalid attempt evidence')
        r=row['report'];proven=r['bundle'] is not None
        if r['status'] not in ('proved_best_recorded','proved_minimum_in_archive','unresolved_budget','no_plan_in_grammar') or proven!=(r['status'] in ('proved_best_recorded','proved_minimum_in_archive')):raise ValueError('inconsistent attempt status')
        if proven and i!=len(attempts)-1:raise ValueError('continued after proof')
        used=charges([row])
        if any(used[k]>getattr(lim,cap) for k,cap in (('trials','trials'),('guard_trials','trials'),('leaf_trials','leaf_trials'),('generated','states'),('archive_nodes','nodes'))):raise ValueError('stage budget exceeded')
        if reproduce and canonical(A.select(d))!=canonical(r):raise ValueError('unreproducible attempt')
    last=attempts[-1]['report']
    if last['bundle'] is None and len(attempts)!=len(stages):raise ValueError('skipped full fallback')
    if report['status']!=last['status'] or canonical(report['bundle'])!=canonical(last['bundle']) or report['resources']!=charges(attempts):raise ValueError('wrong strategy result')
    m=report['resources']
    if any(m[k]>getattr(limits,cap) for k,cap in (('trials','trials'),('leaf_trials','leaf_trials'),('guard_trials','trials'),('generated','states'),('archive_nodes','nodes'))):raise ValueError('resource envelope exceeded')
    return True

def verify_run(task,g,policy,limits,report,reproduce=False):
    p=validate_policy(g,canonical(policy));mode,k,matched=choose(task,p)
    if (report['feature'],report['feature_key'],report['explicit_route'])!=(p['feature'],k,matched):raise ValueError('wrong contextual route')
    return verify_mode(task,g,mode,p['optional'],limits,report,reproduce)

def metrics(rows):
    pos=[r for r in rows if r['task']['positive']];neg=[r for r in rows if not r['task']['positive']]
    proved=[r for r in pos if r['bundle'] is not None]
    out=dict(positive_total=len(pos),covered=len(proved),negative_proofs=sum(r['bundle'] is not None for r in neg),negative_open=sum(r['status']=='unresolved_budget' for r in neg),
             positive_open=sum(r['status']=='unresolved_budget' for r in pos),proof_work=sum(r['bundle']['costs']['work'] for r in proved),
             proof_information=sum(r['bundle']['costs']['information'] for r in proved),fallbacks=sum(len(r['attempts'])>1 for r in rows))
    for k in ('trials','leaf_trials','guard_trials','expanded','generated','index_work','archive_nodes','attempts'):out[k]=sum(r['resources'][k] for r in rows)
    out['charged_probes']=out['trials']+out['leaf_trials']+out['guard_trials']
    # Do not reward a strategy for running out of budget earlier. Completed
    # cases pay actual probes; unresolved cases pay the upper bound of the
    # original envelope (main + guard + leaf), supplied on every report.
    out['objective_probes']=sum(r['resources']['trials']+r['resources']['leaf_trials']+r['resources']['guard_trials'] if r['status']!='unresolved_budget' else 2*r['envelope']['trials']+r['envelope']['leaf_trials'] for r in rows)
    out['objective_expanded']=sum(r['resources']['expanded'] for r in rows if r['status']!='unresolved_budget')
    out['objective_index']=sum(r['resources']['index_work'] for r in rows if r['status']!='unresolved_budget')
    return out

def rank(m,complexity=0):
    return (m['negative_proofs'],m['positive_total']-m['covered'],m['negative_open'],m['proof_work'],m['proof_information'],m['objective_probes'],m['objective_expanded'],m['objective_index'],complexity)

def fit(g,optional,tasks,table,feature):
    def best(ids):
        return min(MODES,key=lambda m:(rank(metrics([table[i][m] for i in ids])),MODES.index(m)))
    default=best(tuple(range(len(tasks))))
    if feature=='global':return make_policy(g,optional,feature,default)
    buckets=defaultdict(list)
    for i,t in enumerate(tasks):buckets[key(t,feature)].append(i)
    # Require repeated observations in a bucket. Unseen or sparse contexts
    # use the training-global strategy; no transfer outcome participates.
    routes=[]
    for k,ids in sorted(buckets.items()):
        if len(ids)<2:continue
        m=best(ids)
        if m!=default:routes.append((k,m))
    return make_policy(g,optional,feature,default,routes)

def policy_metrics(tasks,table,p):
    return metrics([table[i][choose(t,p)[0]] for i,t in enumerate(tasks)])

def descriptor(grammar,optional,train,validation,limits=DEFAULT_LIMITS):
    if grammar.adaptive_policy or not grammar.agenda or not grammar.context_dispatch or limits.solutions!=1:raise ValueError('base dispatch agenda required')
    partitions(train,validation);p=make_policy(grammar,optional)
    if not any(t.positive for t in train) or not any(t.positive for t in validation):raise ValueError('positive training/validation required')
    return canonical(dict(grammar=grammar.to_data(),optional=p['optional'],train=[t.to_data() for t in train],validation=[t.to_data() for t in validation],limits=asdict(limits)))

def decode(data):
    from .synthesis import Grammar
    d=json.loads(data);g=Grammar.from_data(d['grammar']);tr=tuple(Task.from_data(t) for t in d['train']);val=tuple(Task.from_data(t) for t in d['validation']);lim=A.Limits(**d['limits'])
    if descriptor(g,d['optional'],tr,val,lim)!=data:raise ValueError('noncanonical policy experiment')
    return d,g,tr,val,lim

def table(tasks,g,optional,limits):
    return [{m:run_mode(t,g,m,optional,limits) for m in MODES} for t in tasks]

def records(g,optional,tr,train,val,validation):
    # Fixed choices compete against policies fitted only on training.
    candidates=[('fixed_'+m,make_policy(g,optional,default=m)) for m in MODES]
    candidates.extend(('fitted_'+f,fit(g,optional,tr,train,f)) for f in FEATURES)
    return [dict(name=name,policy=p,training=policy_metrics(tr,train,p),validation=policy_metrics(val,validation,p)) for name,p in candidates]

class PolicySpace(S.Space):
    finite=True
    kind='validation-scored contextual agenda policies'
    def __init__(self,data):
        d,g,tr,val,lim=decode(data);optional=d['optional'];self.train=table(tr,g,optional,lim);self.validation=table(val,g,optional,lim)
        self.records=records(g,optional,tr,self.train,val,self.validation)
        self.rows=tuple((i,rank(r['validation'],len(r['policy']['routes']))) for i,r in enumerate(self.records))
    def __iter__(self):return iter(self.rows)
    def size(self):return len(self.rows)
@lru_cache(maxsize=2)
def policy_space(data):return PolicySpace(data)
def domain(data):return T.Node('dom_strategy_policies',T.wrap(data))
def select(data):
    from .evaluate import witness_term
    sp=policy_space(data);x=T.var('_strategy_policy');d=domain(data);pred=x[1][0]==0
    q=T.minimum(x,d,x[1],pred);score=T.fast(q)({})
    r=dict(query=R.encode(q),score=R.encode(score),train=sp.train,validation=sp.validation,records=sp.records,selected=None)
    if score is None:return dict(r,status='no_eligible_policy')
    w=T.exists(x,d,pred&(x[1]==T.wrap(score)));row=witness_term(w,{})['witness']
    return dict(r,status='minimum_in_recorded_policies',witness_query=R.encode(w),witness=R.encode(row),selected=sp.records[row[0]])

def verify(data,report,reproduce=False):
    d,g,tr,val,lim=decode(data)
    for tasks,rows in ((tr,report['train']),(val,report['validation'])):
        if len(tasks)!=len(rows):raise ValueError('wrong evaluation table')
        for t,row in zip(tasks,rows):
            if set(row)!=set(MODES):raise ValueError('wrong strategy enumeration')
            for m in MODES:verify_mode(t,g,m,d['optional'],lim,row[m],reproduce)
    expected=records(g,d['optional'],tr,report['train'],val,report['validation'])
    if canonical(expected)!=canonical(report['records']):raise ValueError('forged fitted profile or validation metrics')
    valid=[(rank(r['validation'],len(r['policy']['routes'])),i) for i,r in enumerate(expected) if r['validation']['negative_proofs']==0]
    if not valid:
        if report['status']!='no_eligible_policy' or report['selected'] is not None or R.decode(report['score']) is not None:raise ValueError('ineligible policy')
    else:
        score,i=min(valid)
        if report['status']!='minimum_in_recorded_policies' or not R.same(score,R.decode(report['score'])) or canonical(report['selected'])!=canonical(expected[i]):raise ValueError('wrong policy winner')
    if reproduce and canonical(select(data))!=canonical(report):raise ValueError('policy query differs')
    return True

def program(context,target,grammar,limits):
    task=Task('adaptive_request',context,(target,))
    r=run(task,grammar,json.loads(grammar.adaptive_policy),replace(limits,solutions=1))
    if r['bundle'] is None:
        if r['status']=='unresolved_budget':raise S.SearchIncomplete('adaptive agenda budget without proof')
        return None
    return P.programs(r['bundle'])[0]

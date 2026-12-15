"""V135: paired policy interventions and uncertainty-gated joint goal order.

Identical original tasks, grammar, priority and limits; only the control
policy changes. Effects are conditional on this bounded search, not
marginal causal claims about individual actions or logical necessity.
"""
from collections import defaultdict
from dataclasses import asdict,replace
from functools import lru_cache
import json
from . import action_learning as W,agenda as A,strategy as Q,terms as T,reasoning as R,spaces as S
canonical=W.canonical
MODES=('baseline','action','goal','lineage','joint_only','joint')
FEATURES=('coarse','context')
SUPPORT=2

def atoms(t):
    # Only free-symbol identities are used for overlap. No names are
    # serialized in a feature; binder labels do not establish equality.
    return frozenset(T.free_vars(t))

def task_key(task,feature):
    if feature not in FEATURES:raise ValueError('unknown joint feature')
    a=[atoms(t) for t in task.targets]
    edges=sum(bool(x&y) for i,x in enumerate(a) for y in a[i+1:])
    coarse=('single' if len(a)==1 else 'coupled' if edges else 'independent')
    if feature=='coarse':return canonical(coarse)
    roots=task.context.assumptions if task.available is None else tuple(task.context.assumptions[i] for i in task.available)
    return canonical((coarse,min(len(a),3),min(edges,3),Q.key(task,'context'),min(len(roots),5)))

def joint_priorities(resolved):
    """Cheap structural opportunity score. Shared open metas may bind
    other obligations; shared ground symbols are only a weaker hint.
    Exact repeated obligations may reuse proof work. None imply validity.
    Counterparts are distinct pending goals, not historical ancestors.
    """
    ms={i:A.metas(t) for i,t in resolved.items()}
    sy={i:atoms(t) for i,t in resolved.items()}
    out={}
    for i,t in resolved.items():
        other=[j for j in resolved if j!=i]
        shared=set().union(*(ms[i]&ms[j] for j in other))
        overlap=sum(bool(sy[i]&sy[j]) for j in other)
        repeats=sum(R.same(t,resolved[j]) for j in other)
        # Prefer constrained goals unless resolving shared metas can
        # provide information for other pending goals.
        out[i]=(len(ms[i])-min(len(shared),2),-min(repeats,3),-min(len(shared),2),-min(overlap,3))
    return out

def validate_profile(g,data):
    p=json.loads(data)
    if type(p) is not dict or set(p)!=set(('kind','grammar_key','lineage','feature','default','routes')) or p['kind']!='agenda_joint_profile_v1' or p['grammar_key']!=Q.grammar_key(g):raise ValueError('foreign joint profile')
    if type(p['lineage']) is not dict or p['lineage'].get('kind')!='agenda_action_profile_v1':raise ValueError('invalid nested lineage')
    old=W.validate_profile(g,canonical(p['lineage']))
    if (old['feature'],old['weight'],old['goal_weight'])!=('context',3,1):raise ValueError('wrong lineage control')
    if p['feature'] not in FEATURES or p['default'] not in MODES:raise ValueError('invalid joint mode')
    rs=p['routes']
    if type(rs) is not list or len(rs)>48 or any(type(r) is not list or len(r)!=2 or type(r[0]) is not str or len(r[0])>2048 or r[1] not in MODES or r[1]==p['default'] for r in rs):raise ValueError('invalid joint routes')
    if rs!=sorted(rs) or len({r[0] for r in rs})!=len(rs) or canonical(p)!=data:raise ValueError('noncanonical joint profile')
    return p

def profile(g,lineage,default='baseline',feature='coarse',routes=()):
    p=dict(kind='agenda_joint_profile_v1',grammar_key=Q.grammar_key(g),lineage=lineage,feature=feature,default=default,routes=[list(x) for x in sorted(routes)])
    validate_profile(g,canonical(p));return p

def mode_for(task,p):
    k=task_key(task,p['feature']);rs=dict(p['routes'])
    return rs.get(k,p['default']),k,k in rs

def effective(a,p):
    task=Q.Task('agenda',a.context,a.targets,available=a.available)
    mode,k,matched=mode_for(task,p)
    route=dict(mode=mode,key=k,matched=matched)
    if mode=='baseline':return None,False,route
    old=dict(p['lineage'])
    if mode in ('goal','joint_only'):old.update(weight=0,actions=[])
    if mode in ('action','joint','joint_only'):old.update(goal_weight=0,goals=[])
    return old,mode in ('joint','joint_only'),route

def measured(task,g,limits):
    d=A.descriptor(task.context,task.targets,g,limits,task.available)
    return dict(descriptor=d,report=A.select(d))

def evidence(task,row,g,limits,reproduce=False):
    d=A.descriptor(task.context,task.targets,g,limits,task.available)
    if row['descriptor']!=d or not A.verify_report(d,row['report']):raise ValueError('foreign paired evidence')
    if reproduce and canonical(row['report'])!=canonical(A.select(d)):raise ValueError('paired search replay differs')
    r=row['report'];s=r['stats']
    if any(s[k]>v for k,v in [('trials',limits.trials),('leaf_trials',limits.leaf_trials),('generated',limits.states)]) or s.get('dispatch',{}).get('guard_trials',0)>limits.trials or len(r['archive']['steps'])>limits.nodes:raise ValueError('counterfactual resource envelope exceeded')
    profile_data=json.loads(g.action_guidance) if g.action_guidance else None
    if profile_data and profile_data['kind']=='agenda_decision_profile_v1':
        control=s.get('action_guidance',{}).get('decision_control')
        if control is not None:
            if control['eligible'] not in (0,1) or control['switched'] not in (0,1) or control['switched']>control['eligible']:raise ValueError('invalid decision control count')
            matched=control['key'] in profile_data['routes']
            if control['matched']!=matched or control['switched']!=int(bool(control['eligible']) and (profile_data['mode']=='always' or (profile_data['mode']=='gated' and matched))):raise ValueError('wrong decision route')
            if control['eligible'] and (type(control['expanded']) is not int or not profile_data['min_pop']<=control['expanded']<=s['expanded']):raise ValueError('wrong decision expansion')
        profile_data=profile_data['prior']
    if profile_data and profile_data['kind']=='agenda_joint_profile_v1':
        p=profile_data;mode,k,matched=mode_for(task,p)
        guide=s.get('action_guidance',{})
        # If leaf generation failed before the agenda, there may be no stats.
        if guide and guide.get('joint_route')!=dict(mode=mode,key=k,matched=matched):raise ValueError('wrong joint route')
        if guide and (guide['guided_pops']!=(s['expanded']-s['expanded']//W.FAIR if mode!='baseline' else 0)):raise ValueError('wrong fair schedule')
    return True

def probes(r):
    s=r['stats'];return s['trials']+s['leaf_trials']+s.get('dispatch',{}).get('guard_trials',0)

def outcome(r,limits):
    # Equal conservative full charge for all unresolved cases. A missing
    # proof cannot receive efficiency credit from cheap early exhaustion.
    b=r['bundle'];status=r['status']
    return (0,b['costs']['work'],b['costs']['information'],probes(r)) if b is not None else (1,int(status=='unresolved_budget'),0,2*limits.trials+limits.leaf_trials if status=='unresolved_budget' else probes(r))

def effect(base,changed,limits):
    x,y=outcome(base,limits),outcome(changed,limits)
    # A resolved bounded nonconstruction versus an open attempt is an
    # operational distinction, never a mathematical negative certificate.
    win=int(y<x);loss=int(y>x)
    comparable=base['bundle'] is not None and changed['bundle'] is not None and x[:3]==y[:3]
    return dict(win=win,loss=loss,comparable=comparable,probe_delta=x[-1]-y[-1] if comparable else None)

def pair_table(tasks,rows,limits,feature):
    groups=defaultdict(dict)
    for t,row in zip(tasks,rows):
        g=groups[task_key(t,feature)]
        for mode in MODES[1:]:
            cell=g.setdefault(mode,dict(wins=0,losses=0,ties=0,comparable=0,probe_delta=0,matched=0,win_sources=set(),negative_proofs=0))
            e=effect(row['runs']['baseline']['report'],row['runs'][mode]['report'],limits)
            cell['wins']+=e['win'];cell['losses']+=e['loss'];cell['ties']+=not(e['win'] or e['loss']);cell['comparable']+=e['comparable'];cell['matched']+=1
            cell['probe_delta']+=e['probe_delta'] or 0
            cell['negative_proofs']+=not t.positive and row['runs'][mode]['report']['bundle'] is not None
            if e['win']:
                cell['win_sources'].add(canonical((t.context.to_data(),sorted(t.available) if t.available is not None else list(range(len(t.context.assumptions))))))
    return [dict(key=k,modes={m:dict(v,win_sources=len(v['win_sources'])) for m,v in modes.items()}) for k,modes in sorted(groups.items())]

def routes(table):
    result=[]
    for row in table:
        # At least two actual wins in distinct original contexts, no observed
        # losses or unexpected proofs. Unknown stays base.
        eligible=[(m,v) for m,v in row['modes'].items() if v['win_sources']>=SUPPORT and not v['losses'] and not v['negative_proofs']]
        if eligible:
            m,_=min(eligible,key=lambda kv:(-kv[1]['wins'],-kv[1]['probe_delta'],MODES.index(kv[0])))
            result.append((row['key'],m))
    return result

def factorial(rows,limits):
    comparisons=(('action','baseline'),('goal','baseline'),('lineage','action'),('lineage','goal'),('joint_only','baseline'),('joint','action'),('joint','joint_only'))
    out={}
    for changed,base in comparisons:
        vals=[effect(r['runs'][base]['report'],r['runs'][changed]['report'],limits) for r in rows]
        out[changed+'_vs_'+base]=dict(wins=sum(e['win'] for e in vals),losses=sum(e['loss'] for e in vals),comparable=sum(e['comparable'] for e in vals),probe_delta=sum(e['probe_delta'] or 0 for e in vals))
    # Difference in differences on matched equal-cost checked proofs only:
    # positive means joint lineage effect saved more probes than additive.
    interaction=[]
    for row in rows:
        r=[row['runs'][m]['report'] for m in ('baseline','action','goal','lineage')]
        costs=[outcome(x,limits) for x in r]
        if all(x['bundle'] is not None for x in r) and len({c[:3] for c in costs})==1:
            b,a,g,j=map(probes,r);interaction.append(a+g-b-j)
    return dict(contrasts=out,interaction=dict(cases=len(interaction),probe_savings=sum(interaction),positive=sum(x>0 for x in interaction),negative=sum(x<0 for x in interaction)))

def descriptor(g,tr,val,limits=Q.DEFAULT_LIMITS):
    if g.adaptive_policy or g.action_guidance or not g.agenda or not g.context_dispatch or limits.solutions!=1:raise ValueError('base dispatched agenda required')
    Q.partitions(tr,val)
    if not any(t.positive for t in tr) or not any(t.positive for t in val):raise ValueError('positive tasks required')
    return canonical(dict(grammar=g.to_data(),training=[t.to_data() for t in tr],validation=[t.to_data() for t in val],limits=asdict(limits)))

def decode(data):
    from .synthesis import Grammar
    d=json.loads(data);g=Grammar.from_data(d['grammar']);tr=tuple(Q.Task.from_data(t) for t in d['training']);val=tuple(Q.Task.from_data(t) for t in d['validation']);lim=A.Limits(**d['limits'])
    if descriptor(g,tr,val,lim)!=data:raise ValueError('noncanonical joint learning descriptor')
    return g,tr,val,lim

def candidates(g,lineage,tables):
    return [(m,profile(g,lineage,m)) for m in MODES]+[('gated_'+f,profile(g,lineage,feature=f,routes=routes(tables[f]))) for f in FEATURES]

def rank(metrics,p):
    return (*W.rank(metrics,p['lineage'])[:-1],len(p['routes']),MODES.index(p['default']))

class PolicySpace(S.Space):
    finite=True
    kind='paired evidence joint-control policy selection'
    def __init__(self,data):
        g,tr,val,lim=decode(data)
        self.training=W.train(tr,g,lim)
        self.observations=W.observations(self.training,'context')
        self.lineage=W.fit_profile(g,self.observations,'context',3,1)
        fixed={m:profile(g,self.lineage,m) for m in MODES}
        self.pairs=[dict(task=t.to_data(),runs={m:measured(t,W.apply(g,p),lim) for m,p in fixed.items()}) for t in tr]
        self.contrasts=factorial(self.pairs,lim)
        self.tables={f:pair_table(tr,self.pairs,lim,f) for f in FEATURES}
        self.records=[]
        for name,p in candidates(g,self.lineage,self.tables):
            rr=[measured(t,W.apply(g,p),lim) for t in val]
            self.records.append(dict(name=name,profile=p,metrics=W.metrics(val,rr,lim),validation=rr))
        self.rows=tuple((i,rank(r['metrics'],r['profile'])) for i,r in enumerate(self.records))
    def __iter__(self):return iter(self.rows)
    def size(self):return len(self.rows)
@lru_cache(maxsize=1)
def policy_space(data):return PolicySpace(data)
def domain(data):return T.Node('dom_joint_policies',T.wrap(data))
def select(data):
    from .evaluate import witness_term
    sp=policy_space(data);x=T.var('_joint_policy');d=domain(data);pred=x[1][0]==0
    q=T.minimum(x,d,x[1],pred);score=T.fast(q)({})
    r=dict(query=R.encode(q),score=R.encode(score),training=sp.training,observations=sp.observations,lineage=sp.lineage,pairs=sp.pairs,contrasts=sp.contrasts,tables=sp.tables,records=sp.records,selected=None)
    if score is None:return dict(r,status='no_eligible_policy')
    w=T.exists(x,d,pred&(x[1]==T.wrap(score)));row=witness_term(w,{})['witness']
    return dict(r,status='minimum_in_recorded_policies',witness_query=R.encode(w),witness=R.encode(row),selected=sp.records[row[0]])

def verify(data,report,reproduce=False):
    g,tr,val,lim=decode(data)
    if len(report['training'])!=len(tr) or len(report['pairs'])!=len(tr):raise ValueError('wrong training count')
    for t,row in zip(tr,report['training']):
        if row['task']!=t.to_data() or len(row['runs'])!=2:raise ValueError('foreign training task')
        for p,r in zip(('primitive','actions'),row['runs']):W.evidence(t,r,g,lim,p,reproduce)
    obs=W.observations(report['training'],'context');lineage=W.fit_profile(g,obs,'context',3,1)
    if canonical(obs)!=canonical(report['observations']) or canonical(lineage)!=canonical(report['lineage']):raise ValueError('wrong lineage fit')
    for t,row in zip(tr,report['pairs']):
        if row['task']!=t.to_data() or set(row['runs'])!=set(MODES):raise ValueError('wrong paired runs')
        for m,r in row['runs'].items():evidence(t,r,W.apply(g,profile(g,lineage,m)),lim,reproduce)
    tables={f:pair_table(tr,report['pairs'],lim,f) for f in FEATURES}
    if canonical(tables)!=canonical(report['tables']) or canonical(factorial(report['pairs'],lim))!=canonical(report['contrasts']):raise ValueError('forged paired credit')
    cs=candidates(g,lineage,tables)
    if len(cs)!=len(report['records']):raise ValueError('wrong candidate count')
    for (name,p),r in zip(cs,report['records']):
        if name!=r['name'] or canonical(p)!=canonical(r['profile']) or len(r['validation'])!=len(val):raise ValueError('wrong candidate')
        for t,row in zip(val,r['validation']):evidence(t,row,W.apply(g,p),lim,reproduce)
        if W.metrics(val,r['validation'],lim)!=r['metrics']:raise ValueError('forged validation counts')
    valid=[(rank(r['metrics'],r['profile']),i) for i,r in enumerate(report['records']) if not r['metrics']['negative_proofs']]
    if not valid:
        if report['status']!='no_eligible_policy' or report['selected'] is not None or R.decode(report['score']) is not None:raise ValueError('wrong empty selection')
    else:
        s,i=min(valid)
        if report['status']!='minimum_in_recorded_policies' or not R.same(s,R.decode(report['score'])) or canonical(report['selected'])!=canonical(report['records'][i]):raise ValueError('wrong selected policy')
    if reproduce and canonical(select(data))!=canonical(report):raise ValueError('ordinary joint policy replay differs')
    return True

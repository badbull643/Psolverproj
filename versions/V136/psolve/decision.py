"""V136: replay-addressed exact-state decision interventions.

A checkpoint is a portable descriptor + exact popped-state/frontier
witness. Reconstruct via normal deterministic replay, never inject
untrusted state or proof registers. Only then change ONE pending-goal
selection. Two separate reconstructed continuations share no mutations.
The experiment includes replay cost; proof validity remains independent.
"""
from dataclasses import dataclass,asdict,replace
from collections import defaultdict
from functools import lru_cache
from hashlib import sha256
import json
from . import agenda as A,action_learning as W,joint_learning as J,strategy as Q,terms as T,reasoning as R,proofopt as P,obligations as O,spaces as S
canonical=W.canonical
MIN_POP=2
SUPPORT=2
FEATURES=('coarse','context')
MODES=('incumbent','always','gated')
CANDIDATES=('incumbent','always','gated_coarse','gated_context')

@dataclass(frozen=True)
class Quota:
    trials:int=128
    guard_trials:int=128
    states:int=96
    nodes:int=64
    expansions:int=48
    def __post_init__(self):
        if any(type(v) is not int or not 1<=v<=4096 for v in asdict(self).values()):raise ValueError('invalid decision continuation quota')

def digest(x):return sha256(canonical(x).encode()).hexdigest()
def state_data(st):
    return R.encode((tuple((g.term,g.depth,g.ancestors) for g in st.goals),st.choices,tuple(sorted(st.bindings.items())),st.cost))
def heap_data(heap):return [[*q[:-1],state_data(q[-1])] for q in heap]
def index_data(ix):
    return dict(all=ix.all,paths=R.encode(tuple(sorted(ix.paths.items()))),
                tokens=R.encode(tuple(sorted(ix.tokens.items()))))
def counters(a):
    return dict(trials=a.trials,guard_trials=a.dispatcher.stats['guard_trials'] if a.dispatcher else 0,
        leaf_trials=a.leaf_trials,generated=a.generated,expanded=a.expanded,nodes=len(a.steps),
        completed=a.completed,cycles=a.cycles,calls=a.calls,leaves=a.leaves,rejected=a.rejected,
        deduplicated=a.deduplicated,partial_matches=a.partial_matches,direct_hits=a.direct_hits,peak_queue=a.peak_queue)
def charge(c):return c['trials']+c['guard_trials']+c['leaf_trials']

def alternative(st,resolved,incumbent):
    # Distinct currently resolved goal, not a duplicate choice.
    others=[i for i,t in resolved.items() if i!=incumbent and not R.same(t,resolved[incumbent])]
    if not others:return None
    ranks=J.joint_priorities(resolved)
    return min(others,key=lambda i:(ranks[i],len(A.metas(resolved[i])),i))

def decision_keys(a,st,resolved,i,j,fs):
    def shape(k):
        m=A.metas(resolved[k]);other=set().union(*(A.metas(t) for z,t in resolved.items() if z!=k))
        return (fs[k]['coarse'],min(len(m&other),2),min(st.goals[k].depth,4))
    coarse=canonical((min(len(resolved),3),shape(i),shape(j)))
    context=canonical((coarse,fs[i]['context'],fs[j]['context'],min(a.expanded//4,3),min(len(a.idx[resolved[i].op]),4),min(len(a.idx[resolved[j].op]),4)))
    return dict(coarse=coarse,context=context)

def snapshot(a,st,sid,resolved,i,j,keys,base,guided,active,seen,states,gains,trace,event_id):
    d=a.dispatcher
    dispatch=None if d is None else dict(stats=dict(d.stats),dynamic=sorted(d.dynamic),active=sorted(d.active),
        initial_tags=sorted(d.initial_tags),guard_budget=d.guard_budget,guard_cache=sorted(d.guard_cache.items()),
        facts={k:index_data(ix) for k,ix in sorted(d.facts.items())},
        outputs={k:index_data(ix) for k,ix in sorted(d.outputs.items())})
    # No live objects or authority transferred. Includes actual queue order,
    # stale entries, rejected/seen identities, exact bindings and provenance.
    # Dicts that will mutate later are frozen by canonical serialization.
    data=dict(kind='agenda_decision_snapshot_v1',limits=asdict(a.limits),
        priority=a.priority,available=list(a.available),state=sid,expanded=a.expanded,current=state_data(st),
        pending=R.encode(tuple(sorted(resolved.items()))),incumbent=i,alternative=j,keys=keys,
        base=heap_data(base),guided=heap_data(guided),active=sorted(active),seen=sorted(seen.items()),
        gains=list(gains),trace=trace,event_id=event_id,counters=counters(a),guide=a.action_stats,
        archive=P.archive(a.context,a.steps),facts=R.encode(tuple(a.facts)),intern=sorted(a.intern.items()),
        calls=a.call_records,idx={k:list(v) for k,v in sorted(a.idx.items())},
        foot={str(k):sorted(v) for k,v in sorted(a.foot.items())},direct_done=sorted(a.direct_done),
        reasons=sorted(a.reasons),dispatch=dispatch)
    return json.loads(canonical(data))

def validate_profile(g,data):
    p=json.loads(data)
    if type(p) is not dict or set(p)!=set(('kind','grammar_key','prior','mode','feature','routes','min_pop')) or p['kind']!='agenda_decision_profile_v1' or p['grammar_key']!=Q.grammar_key(g):raise ValueError('foreign decision profile')
    if type(p['prior']) is not dict or p['prior'].get('kind')!='agenda_joint_profile_v1':raise ValueError('expected V135 prior profile')
    W.validate_profile(g,canonical(p['prior']))
    if p['mode'] not in MODES or p['feature'] not in FEATURES or type(p['min_pop']) is not int or p['min_pop']!=MIN_POP:raise ValueError('invalid decision profile')
    routes=p['routes']
    if type(routes) is not list or len(routes)>512 or any(type(k) is not str or len(k)>4096 for k in routes) or routes!=sorted(set(routes)) or (p['mode']!='gated' and routes) or canonical(p)!=data:raise ValueError('invalid decision routes')
    return p

def profile(g,prior,mode='incumbent',feature='coarse',routes=()):
    p=dict(kind='agenda_decision_profile_v1',grammar_key=Q.grammar_key(g),prior=prior,mode=mode,feature=feature,routes=sorted(routes),min_pop=MIN_POP)
    validate_profile(g,canonical(p));return p

class LiveControl:
    def __init__(self,p):self.p=p;self.done=False
    def start(self,a):a.action_stats['decision_control']=dict(eligible=0,switched=0,key=None,matched=False,expanded=None)
    def stop(self,a):return False
    def choose(self,a,st,sid,resolved,i,baseline,fs,*unused):
        if self.done or a.expanded<MIN_POP or len(resolved)<2 or self.p['mode']=='incumbent':return i
        j=alternative(st,resolved,i)
        if j is None:return i
        self.done=True;keys=decision_keys(a,st,resolved,i,j,fs);k=keys[self.p['feature']]
        matched=k in self.p['routes'];switch=self.p['mode']=='always' or (self.p['mode']=='gated' and matched)
        a.action_stats['decision_control']=dict(eligible=1,switched=int(switch),key=k,matched=matched,expanded=a.expanded)
        return j if switch else i

class ProbeControl:
    def __init__(self,expected=None,option=None,quota=Quota(),min_pop=MIN_POP):
        if type(min_pop) is not int or not MIN_POP<=min_pop<=4096:raise ValueError('invalid checkpoint threshold')
        self.expected=expected;self.option=option;self.quota=quota;self.min_pop=min_pop;self.record=None;self.start_counts=None;self.stop_at=None
    def start(self,a):pass  # no difference in the prefix counters
    def stop(self,a):return self.stop_at is not None and a.expanded>=self.stop_at
    def choose(self,a,st,sid,resolved,i,baseline,fs,base,guided,active,seen,states,gains,trace,event_id):
        if self.record is not None or a.expanded<self.min_pop or len(resolved)<2:return i
        j=alternative(st,resolved,i)
        if j is None:return i
        keys=decision_keys(a,st,resolved,i,j,fs)
        snap=snapshot(a,st,sid,resolved,i,j,keys,base,guided,active,seen,states,gains,trace,event_id)
        self.record=snap;self.start_counts=counters(a)
        if self.expected is None:return i
        if canonical(snap)!=canonical(self.expected):raise ValueError('exact decision prefix does not replay')
        q=self.quota;c=self.start_counts;l=a.limits
        a.limits=replace(l,trials=min(l.trials,c['trials']+q.trials),states=min(l.states,c['generated']+q.states),nodes=min(l.nodes,c['nodes']+q.nodes))
        if a.dispatcher:a.dispatcher.guard_budget=min(a.dispatcher.guard_budget,c['guard_trials']+q.guard_trials)
        self.stop_at=a.expanded+q.expansions-1 # selected pop is first continuation expansion
        return j if self.option=='alternative' else i

def execute(data,ctrl):
    from .synthesis import Grammar
    d=json.loads(data);g=Grammar.from_data(d['grammar'])
    if not g.agenda or not g.context_dispatch or g.adaptive_policy or not g.action_guidance or json.loads(g.action_guidance)['kind']!='agenda_joint_profile_v1' or d.get('trace') is not True:
        raise ValueError('experiment needs traced V135 dispatched agenda')
    c=O.context_from_data(d['context']);ts=R.decode(d['targets']);lim=A.Limits(**d['limits'])
    if lim.solutions!=1:raise ValueError('first witness experiment required')
    a=A.Agenda(c,g,ts,lim,d['available'],d.get('priority','primitive'),True,ctrl)
    row=min(a.rows,key=lambda r:(r[1],r[0])) if a.rows else None
    stats=a.stats();partial=bool(stats['reasons'] or stats['archive']['reasons'])
    report=dict(objective='steps',score=None if row is None else row[1],stats=stats,archive=a.archive,calls=a.call_records,
        bundle=None if row is None else a.optimizer.bundle(row[0]),status=('unresolved_budget' if partial else 'no_plan_in_grammar') if row is None else ('proved_best_recorded' if partial else 'proved_minimum_in_archive'))
    # Independent original-context replay; the snapshot is not a proof.
    A.verify_report(data,report)
    return report,counters(a)

def capture(data,min_pop=MIN_POP):
    ctrl=ProbeControl(min_pop=min_pop);r,c=execute(data,ctrl)
    snap=ctrl.record
    out=dict(descriptor=data,snapshot=snap,snapshot_sha256=None if snap is None else digest(snap),baseline=r,counts=c)
    if min_pop!=MIN_POP:out['min_pop']=min_pop
    return out

def continuation(cap,option,q):
    if option not in ('incumbent','alternative') or cap['snapshot'] is None or cap['snapshot_sha256']!=digest(cap['snapshot']):raise ValueError('invalid decision witness')
    ctrl=ProbeControl(cap['snapshot'],option,q,cap.get('min_pop',MIN_POP));r,c=execute(cap['descriptor'],ctrl)
    if ctrl.record is None:raise ValueError('decision not reached')
    start=ctrl.start_counts;delta={k:c[k]-start[k] for k in c}
    # expanded count includes the already popped first intervened state
    delta['expanded']+=1
    for k,v in asdict(q).items():
        if not 0<=delta[{'states':'generated','expansions':'expanded'}.get(k,k)]<=v:raise ValueError('continuation exceeds quota')
    if delta['leaf_trials']!=0:raise ValueError('continuation rebuilt leaf catalogue')
    return dict(option=option,snapshot_sha256=digest(ctrl.record),quota=asdict(q),report=r,counts=c,continuation=delta,prefix_probes=charge(start),continuation_probes=charge(delta))

def comparable(a,b):
    x=a['report']['bundle'];y=b['report']['bundle']
    return x is not None and y is not None and (x['costs']['work'],x['costs']['information'])==(y['costs']['work'],y['costs']['information'])

def choose_continuation(a,b):
    # Ordinary finite min/witness over the two measured comparable outcomes.
    # Order fixes the incumbent tie-break. Not an inference or global optimum.
    from .evaluate import witness_term
    if not comparable(a,b):return None
    rows=((0,a['continuation_probes']),(1,b['continuation_probes']))
    x=T.var('_decision_alternative');d=T.wrap(rows)
    q=T.minimum(x,d,x[1]);score=T.fast(q)({})
    w=T.exists(x,d,x[1]==score);row=witness_term(w,{})['witness']
    return dict(query=R.encode(q),score=score,witness_query=R.encode(w),witness=R.encode(row),
                selected=('incumbent','alternative')[row[0]])

def summarize_effect(cap,a,b):
    same=comparable(a,b)
    diff=a['continuation_probes']-b['continuation_probes'] if same else None
    cost=sum(charge(r['counts']) for r in (a,b))
    total=cost+charge(cap['counts']);saving=max(0,diff or 0)
    return dict(comparable=same,delta=diff,win=same and diff>0,loss=same and diff<0,uncertain=not same,minimum=choose_continuation(a,b),
             paired_replay_probes=cost,capture_probes=charge(cap['counts']),total_experiment_probes=total,
             ideal_local_probe_saving=saving,one_purchase_net= saving-total,
             break_even_reuses=None if not saving else (total+saving-1)//saving)

def pair(data,q,min_pop=MIN_POP):
    cap=capture(data,min_pop)
    if cap['snapshot'] is None:return dict(capture=cap,branches=[],effect=None)
    a,b=[continuation(cap,m,q) for m in ('incumbent','alternative')]
    return dict(capture=cap,branches=[a,b],effect=summarize_effect(cap,a,b))

def check_counts(report,c):
    s=report['stats']
    names=dict(trials='trials',leaf_trials='leaf_trials',generated='generated',expanded='expanded',completed='completed',cycles='cycle_rejections',
        calls='definition_calls',leaves='leaf_proofs',rejected='rejected',deduplicated='deduplicated',partial_matches='partial_matches',direct_hits='direct_cache_hits',peak_queue='peak_queue')
    expected={k:s[v] for k,v in names.items()};expected.update(nodes=len(report['archive']['steps']),guard_trials=s.get('dispatch',{}).get('guard_trials',0))
    if c!=expected:raise ValueError('wrong decision counters')

def check_branch(cap,r,q):
    check_counts(r['report'],r['counts']);start=cap['snapshot']['counters'];c=r['counts']
    if set(start)!=set(c) or any(type(v) is not int or v<0 for v in start.values()):raise ValueError('wrong prefix counts')
    delta={k:c[k]-start[k] for k in c};delta['expanded']+=1
    if delta!=r['continuation'] or r['prefix_probes']!=charge(start) or r['continuation_probes']!=charge(delta) or any(v<0 for v in delta.values()):raise ValueError('wrong continuation counts')
    if delta['leaf_trials'] or any(delta[{'states':'generated','expansions':'expanded'}.get(k,k)]>v for k,v in asdict(q).items()):raise ValueError('continuation exceeds quota')
    original=json.loads(cap['descriptor'])['limits']
    if any(c[k]>original[v] for k,v in [('trials','trials'),('guard_trials','trials'),('leaf_trials','leaf_trials'),('generated','states'),('nodes','nodes')]):raise ValueError('original resource envelope exceeded')


def verify_pair(data,q,record,reproduce=False,min_pop=MIN_POP):
    cap=record['capture']
    if cap.get('min_pop',MIN_POP)!=min_pop:raise ValueError('wrong checkpoint threshold')
    if cap['descriptor']!=data or not A.verify_report(data,cap['baseline']):raise ValueError('foreign checkpoint')
    check_counts(cap['baseline'],cap['counts'])
    if (cap['snapshot'] is None)!=(cap['snapshot_sha256'] is None):raise ValueError('bad snapshot identity')
    if cap['snapshot'] is not None:
        if digest(cap['snapshot'])!=cap['snapshot_sha256'] or len(record['branches'])!=2:raise ValueError('bad snapshot digest')
        for m,r in zip(('incumbent','alternative'),record['branches']):
            if r['option']!=m or r['snapshot_sha256']!=cap['snapshot_sha256'] or r['quota']!=asdict(q) or not A.verify_report(data,r['report']):raise ValueError('foreign branch')
            check_branch(cap,r,q)
        if record['effect']!=summarize_effect(cap,*record['branches']):raise ValueError('forged local effect')
    elif record['branches'] or record['effect'] is not None:raise ValueError('unreached decision cannot have an effect')
    if reproduce and canonical(record)!=canonical(pair(data,q,min_pop)):raise ValueError('decision experiments did not reproduce')
    return True

def table(tasks,records,feature):
    groups=defaultdict(lambda:dict(wins=0,losses=0,ties=0,uncertain=0,delta=0,sources=set(),negative_proofs=0))
    for t,r in zip(tasks,records):
        e=r['effect']
        if e is None:continue
        k=r['capture']['snapshot']['keys'][feature];c=groups[k]
        c['wins']+=e['win'];c['losses']+=e['loss'];c['uncertain']+=e['uncertain'];c['ties']+=e['comparable'] and not(e['win'] or e['loss']);c['delta']+=e['delta'] or 0
        c['negative_proofs']+=not t.positive and r['branches'][1]['report']['bundle'] is not None
        if e['win']:c['sources'].add(canonical((t.context.to_data(),sorted(t.available) if t.available is not None else list(range(len(t.context.assumptions))))))
    return [dict(key=k,**{n:(len(v) if n=='sources' else v) for n,v in c.items()}) for k,c in sorted(groups.items())]

def routes(tbl):return [r['key'] for r in tbl if r['sources']>=SUPPORT and not(r['losses'] or r['uncertain'] or r['negative_proofs'])]

def candidates(g,prior,tables):
    return [('incumbent',profile(g,prior)),('always',profile(g,prior,'always'))]+[('gated_'+f,profile(g,prior,'gated',f,routes(tables[f]))) for f in FEATURES]

def descriptor(g,prior,tr,val,lim=Q.DEFAULT_LIMITS,q=Quota()):
    if g.action_guidance or g.adaptive_policy or not g.agenda or not g.context_dispatch or lim.solutions!=1:raise ValueError('unconfigured dispatch required')
    W.validate_profile(g,canonical(prior))
    if prior['kind']!='agenda_joint_profile_v1':raise ValueError('prior must be V135')
    Q.partitions(tr,val)
    return canonical(dict(grammar=g.to_data(),prior=prior,training=[t.to_data() for t in tr],validation=[t.to_data() for t in val],limits=asdict(lim),quota=asdict(q)))

def decode(data):
    from .synthesis import Grammar
    d=json.loads(data);g=Grammar.from_data(d['grammar']);tr=tuple(Q.Task.from_data(t) for t in d['training']);val=tuple(Q.Task.from_data(t) for t in d['validation']);lim=A.Limits(**d['limits']);q=Quota(**d['quota'])
    if descriptor(g,d['prior'],tr,val,lim,q)!=data:raise ValueError('noncanonical decision descriptor')
    return g,d['prior'],tr,val,lim,q

def probe_descriptor(task,g,prior,lim):return A.descriptor(task.context,task.targets,W.apply(g,prior),lim,task.available,trace=True)
def measured(t,g,lim):return J.measured(t,g,lim)
def rank(m,p):return (*W.rank(m,p['prior']['lineage'])[:-1],len(p['routes']),MODES.index(p['mode']))

class PolicySpace(S.Space):
    finite=True
    kind='exact-state intervention evidence policy selection'
    def __init__(self,data):
        g,prior,tr,val,lim,q=decode(data)
        self.pairs=[pair(probe_descriptor(t,g,prior,lim),q) for t in tr]
        self.tables={f:table(tr,self.pairs,f) for f in FEATURES};self.records=[]
        for name,p in candidates(g,prior,self.tables):
            rows=[measured(t,W.apply(g,p),lim) for t in val]
            self.records.append(dict(name=name,profile=p,validation=rows,metrics=W.metrics(val,rows,lim)))
        self.rows=tuple((i,rank(r['metrics'],r['profile'])) for i,r in enumerate(self.records))
    def __iter__(self):return iter(self.rows)
    def size(self):return len(self.rows)
@lru_cache(maxsize=1)
def policy_space(data):return PolicySpace(data)
def domain(data):return T.Node('dom_decision_policies',T.wrap(data))
def select(data):
    from .evaluate import witness_term
    sp=policy_space(data);x=T.var('_decision_policy');d=domain(data);pred=x[1][0]==0
    t=T.minimum(x,d,x[1],pred);score=T.fast(t)({})
    r=dict(query=R.encode(t),score=R.encode(score),pairs=sp.pairs,tables=sp.tables,records=sp.records,selected=None)
    if score is None:return dict(r,status='no_eligible_policy')
    w=T.exists(x,d,pred&(x[1]==T.wrap(score)));row=witness_term(w,{})['witness']
    return dict(r,status='minimum_in_recorded_policies',witness_query=R.encode(w),witness=R.encode(row),selected=sp.records[row[0]])

def verify(data,r,reproduce=False):
    g,prior,tr,val,lim,q=decode(data)
    if len(r['pairs'])!=len(tr):raise ValueError('wrong training count')
    for t,p in zip(tr,r['pairs']):verify_pair(probe_descriptor(t,g,prior,lim),q,p,reproduce)
    tables={f:table(tr,r['pairs'],f) for f in FEATURES}
    if canonical(tables)!=canonical(r['tables']):raise ValueError('wrong local effect tables')
    cs=candidates(g,prior,tables)
    if len(cs)!=len(r['records']):raise ValueError('wrong candidate count')
    for (name,p),rec in zip(cs,r['records']):
        if name!=rec['name'] or canonical(p)!=canonical(rec['profile']) or len(rec['validation'])!=len(val):raise ValueError('wrong candidate')
        for t,row in zip(val,rec['validation']):J.evidence(t,row,W.apply(g,p),lim,reproduce)
        if W.metrics(val,rec['validation'],lim)!=rec['metrics']:raise ValueError('wrong validation metrics')
    valid=[(rank(x['metrics'],x['profile']),i) for i,x in enumerate(r['records']) if not x['metrics']['negative_proofs']]
    if valid:
        score,i=min(valid)
        if r['status']!='minimum_in_recorded_policies' or not R.same(score,R.decode(r['score'])) or canonical(r['selected'])!=canonical(r['records'][i]):raise ValueError('wrong selected decision policy')
    elif r['status']!='no_eligible_policy' or r['selected'] is not None or R.decode(r['score']) is not None:raise ValueError('wrong empty decision policy')
    if reproduce and canonical(select(data))!=canonical(r):raise ValueError('decision minimum replay differs')
    return True

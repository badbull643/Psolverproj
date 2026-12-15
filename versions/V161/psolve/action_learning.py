"""V134: observed action utility and a shared, fairly interleaved agenda.

Successful lineage credit is observational, never mathematical authority.
Unvisited offers are censored; a visited but uncredited edge is not a
refutation. The scheduler only changes order in the checked agenda.
"""
from collections import defaultdict
from dataclasses import asdict,replace
from functools import lru_cache
import heapq,json
from . import agenda as A,strategy as Q,definitions as D,terms as T,reasoning as R,proofopt as P,spaces as S
canonical=D.canonical
FEATURES=('coarse','context')
FAIR=4
CAP=512
SPECS=(('baseline',None,0,0),('neutral','coarse',0,0),('action_coarse','coarse',1,0),
       ('action_context','context',1,0),('joint_coarse','coarse',1,1),
       ('joint_context','context',1,1),('strong_context','context',3,1))

def validate_profile(g,data):
    p=json.loads(data)
    if type(p) is dict and p.get('kind')=='agenda_decision_profile_v1':
        from .decision import validate_profile as validate_decision
        return validate_decision(g,data)
    if type(p) is dict and p.get('kind')=='agenda_joint_profile_v1':
        from .joint_learning import validate_profile as validate_joint
        return validate_joint(g,data)
    if type(p) is not dict or set(p)!=set(('kind','grammar_key','feature','weight','goal_weight','fair_every','actions','goals')) or p['kind']!='agenda_action_profile_v1' or p['grammar_key']!=Q.grammar_key(g):raise ValueError('foreign action profile')
    if not g.agenda or not g.context_dispatch or p['feature'] not in FEATURES or type(p['weight']) is not int or p['weight'] not in (0,1,3) or type(p['goal_weight']) is not int or p['goal_weight'] not in (0,1) or type(p['fair_every']) is not int or p['fair_every']!=FAIR:raise ValueError('invalid action guidance')
    for name in ('actions','goals'):
        xs=p[name]
        if type(xs) is not list or len(xs)>CAP or any(type(x) is not list or len(x)!=2 or type(x[0]) is not str or len(x[0])>2048 or type(x[1]) is not int or not 1<=x[1]<=8 for x in xs):raise ValueError('invalid action rewards')
        if xs!=sorted(xs) or len({x[0] for x in xs})!=len(xs):raise ValueError('noncanonical reward table')
    if (not p['weight'] and p['actions']) or (not p['goal_weight'] and p['goals']) or canonical(p)!=data:raise ValueError('noncanonical action profile')
    return p

def profile(g,feature,weight,goal_weight,actions=(),goals=()):
    p=dict(kind='agenda_action_profile_v1',grammar_key=Q.grammar_key(g),feature=feature,weight=weight,goal_weight=goal_weight,fair_every=FAIR,
           actions=[list(x) for x in sorted(actions)] if weight else [],goals=[list(x) for x in sorted(goals)] if goal_weight else [])
    validate_profile(g,canonical(p));return p

def goal_features(a,t,g,pending):
    coarse=canonical((t.op,tuple(x.op if isinstance(x,T.Node) else type(x).__name__ for x in t.args),min(len(A.metas(t)),2)))
    context=canonical((coarse,tuple(sorted({a.roots[i].op for i in a.available})),min(g.depth,4),min(len(a.idx[t.op]),4),min(pending,3)))
    return dict(coarse=coarse,context=context)

def action_key(key,token):return canonical((key,token))
def fact_token(a,j):return ('fact','root' if j<a.n else 'derived')
def call_token(d,out):return ('call',d.name,out)

def search(a,resume=None):
    """Trace and guided variant of V130 agenda. No state, fact or action is
    filtered by empirical scores. Two heaps refer to ONE accepted frontier:
    every fourth actual pop uses the original cost order when guidance is
    enabled. Lazy stale keys never count as expansions.
    """
    p=validate_profile(a.grammar,a.grammar.action_guidance) if a.grammar.action_guidance else None
    joint=False;route=None
    control=getattr(a,'decision_controller',None)
    if p and p['kind']=='agenda_decision_profile_v1':
        from .decision import LiveControl
        if control is not None:raise ValueError('nested decision experiment')
        control=LiveControl(p)
        p=p['prior']
    if p and p['kind']=='agenda_joint_profile_v1':
        from .joint_learning import effective
        p,joint,route=effective(a,p)
    rewards=dict(p['actions']) if p else {};goals=dict(p['goals']) if p else {}
    if resume is None:
        base=[];guided=[];active=set();seen={};states=[];gains=[]
        trace=dict(kind='agenda_action_trace_v1',states=states,expansions=[],completed=[])
        if a.trace_requested:a.action_trace=trace
        stats=dict(base_pops=0,guided_pops=0,action_lookups=0,goal_lookups=0,rewarded_offers=0,goal_reorders=0,
                   call_reorders=0,stale_pops=0,trace_events=0)
        if route is not None:stats.update(joint_route=route,joint_lookups=0,joint_reorders=0)
        a.action_stats=stats
        if control is not None:control.start(a)
    else:
        # Trusted in-process fork only; no serialized raw-state injection.
        base,guided,active,seen,states,gains,trace,event_id=(resume[k] for k in ('base','guided','active','seen','states','gains','trace','event_id'))
        stats=a.action_stats
        if a.trace_requested:a.action_trace=trace
    def reward(features,token):
        if p is None or not p['weight']:return 0
        stats['action_lookups']+=1
        return rewards.get(action_key(features[p['feature']],token),0)
    def offer(st,parent=None,event=None,features=None):
        if a.generated>=a.limits.states:a.reasons.add('state_budget');return 'state_budget',None
        k=a.state_key(st)
        if k in seen:a.deduplicated+=1;return 'deduplicated',None
        i=len(states);seen[k]=i;a.generated+=1;active.add(i)
        pending=sum(c is None for c in st.choices);b=(st.cost+pending,st.cost,pending,i)
        bonus=0 if p is None or event is None else p['weight']*reward(features,event['action'])
        gain=min(96,(gains[parent] if parent is not None else 0)+bonus)
        if bonus:stats['rewarded_offers']+=1
        gains.append(gain)
        states.append(dict(parent=parent,event=None if event is None else event['id'],base=list(b),gain=gain))
        heapq.heappush(base,(*b,st))
        if p is not None:heapq.heappush(guided,(4*b[0]-gain,*b[1:],st))
        a.peak_queue=max(a.peak_queue,len(active))
        return 'offered',i
    if resume is None:
        offer(A.State(tuple(A.Goal(t,a.limits.depth) for t in a.targets),(None,)*len(a.targets),{}))
        event_id=0
    while active or resume is not None:
        resumed=resume is not None
        if resumed:
            # The popped row and rank/reward counter changes are already part
            # of the fork. Do not pop or rank the same state twice.
            st,sid,resolved,i,baseline,fs=resume['first']
            row=trace['expansions'][-1];use_guided=row['queue']=='guided'
            start=a.trials;guard0=a.dispatcher.stats['guard_trials'] if a.dispatcher else 0
            resume=None
        else:
            if control is not None and control.stop(a):
                a.reasons.add('decision_expansion_budget');break
            use_guided=p is not None and (a.expanded+1)%FAIR!=0
            heap=guided if use_guided else base
            while heap:
                _,_,_,sid,st=heapq.heappop(heap)
                if sid in active:break
                stats['stale_pops']+=1
            else:raise ValueError('frontier accounting mismatch')
            active.remove(sid);a.expanded+=1;stats['guided_pops' if use_guided else 'base_pops']+=1
            pending=[i for i,c in enumerate(st.choices) if c is None]
            row=dict(state=sid,queue='guided' if use_guided else 'base',goal=None,alternatives=[],events=[],trials=0,guard_trials=0,outcome=None)
            trace['expansions'].append(row);start=a.trials;guard0=a.dispatcher.stats['guard_trials'] if a.dispatcher else 0
        try:
            if not resumed:
                if not pending:
                    if a.compile(st):
                        a.completed+=1;trace['completed'].append(sid);row['outcome']='checked_completion'
                        if a.completed>=a.limits.solutions:
                            if active:a.reasons.add('solution_budget')
                            break
                    else:row['outcome']='compile_rejected'
                    continue
                resolved={i:A.resolve(st.goals[i].term,st.bindings) for i in pending}
                def rank(i):
                    t=resolved[i];return (len(A.metas(t)),len(a.idx[t.op])+len(a.by_output[t.op]),i)
                baseline=min(pending,key=rank)
                fs={i:goal_features(a,resolved[i],st.goals[i],len(pending)) for i in pending}
                row['alternatives']=[dict(index=i,features=fs[i]) for i in pending]
                def grank(i):
                    stats['goal_lookups']+=1
                    return (-goals.get(fs[i][p['feature']],0)*p['goal_weight'],*rank(i))
                if use_guided and joint:
                    from .joint_learning import joint_priorities
                    costs=joint_priorities(resolved);stats['joint_lookups']+=len(costs)
                    i=min(pending,key=lambda i:(costs[i],*rank(i)))
                    if i!=baseline:stats['joint_reorders']+=1
                else:i=min(pending,key=grank) if use_guided and p['goal_weight'] else baseline
                if control is not None:
                    i=control.choose(a,st,sid,resolved,i,baseline,fs,base,guided,active,seen,states,gains,trace,event_id)
            if i!=baseline:stats['goal_reorders']+=1
            g=st.goals[i];t=resolved[i];features=fs[i];row['goal']=dict(index=i,features=features,baseline=baseline)
            if any(R.same(t,A.resolve(st.goals[j].term,st.bindings)) for j in g.ancestors):
                a.cycles+=1;row['outcome']='cycle';continue
            def new_event(token,status='mismatch',guard=0):
                nonlocal event_id
                e=dict(id=event_id,action=list(token),status=status,child=None,probes=1,guard_probes=guard)
                event_id+=1;stats['trace_events']+=1;row['events'].append(e);return e
            def lost(j):new_event(fact_token(a,j))
            def factrank(j):return -reward(features,fact_token(a,j))
            for j,s in a.candidates(t,st.bindings,factrank if use_guided and p['weight'] else None,lost):
                e=new_event(fact_token(a,j),'interrupted');ch=list(st.choices);ch[i]=('fact',j)
                e['status'],e['child']=offer(A.State(st.goals,tuple(ch),s,st.cost+(len(a.foot[j]) if a.priority=='primitive' else int(bool(a.foot[j])))),sid,e,features)
            if g.depth<=0:row['outcome']='expanded';continue
            options=a.by_output[t.op] if a.dispatcher is None else a.dispatcher.output_rows(t)
            if use_guided and p['weight']:
                orig=tuple(options);options=sorted(orig,key=lambda v:-reward(features,call_token(v[0],v[2])))
                if tuple((v[0].name,v[2]) for v in options)!=tuple((v[0].name,v[2]) for v in orig):stats['call_reorders']+=1
            for d,c,out,pat in options:
                a.tick();ns=len(st.goals);e=new_event(call_token(d,out),'interrupted');s=A.unify(t,A.rename(pat,ns),st.bindings)
                if s is None:e['status']='mismatch';continue
                children=tuple(A.Goal(A.rename(x,ns),g.depth-1,g.ancestors+(i,)) for x in c.inputs)
                if a.dispatcher:
                    before=a.dispatcher.stats['guard_trials'];ok=a.dispatcher.supported(children,s);e['guard_probes']=a.dispatcher.stats['guard_trials']-before
                    if not ok:e['status']='guard_rejected';continue
                refs=tuple(range(ns,ns+len(children)));ch=list(st.choices);ch[i]=('call',d.name,out,refs)
                e['status'],e['child']=offer(A.State(st.goals+children,tuple(ch)+(None,)*len(children),s,st.cost+(len(d.procedure.code) if a.priority=='primitive' else 1)),sid,e,features)
            row['outcome']='expanded'
        finally:
            row['trials']=a.trials-start;row['guard_trials']=(a.dispatcher.stats['guard_trials'] if a.dispatcher else 0)-guard0
            if row['outcome'] is None:row['outcome']='interrupted'

def inspect_trace(report):
    """Check lineage/counter consistency without treating it as proof evidence.
    Exact event/counter authenticity requires deterministic search replay.
    """
    t=report.get('action_trace')
    if t is None:
        if report['stats']['generated']!=0:raise ValueError('missing trace')
        return {},set(),set()
    states=t['states'];ex=t['expansions'];stats=report['stats']
    if t['kind']!='agenda_action_trace_v1' or len(states)!=stats['generated'] or len(ex)!=stats['expanded']:raise ValueError('trace counts disagree')
    popped={x['state'] for x in ex}
    if len(popped)!=len(ex) or any(type(i) is not int or not 0<=i<len(states) for i in popped):raise ValueError('invalid pop set')
    if sum(x['trials'] for x in ex)!=stats['trials'] or sum(x['guard_trials'] for x in ex)!=stats.get('dispatch',{}).get('guard_trials',0):raise ValueError('trace probe totals disagree')
    if states and (states[0]['parent'] is not None or states[0]['event'] is not None):raise ValueError('bad initial state')
    events={};offered=set();pop_order={x['state']:i for i,x in enumerate(ex)}
    if any(len(s['base'])!=4 or s['base'][3]!=i or type(s['gain']) is not int or not 0<=s['gain']<=96 for i,s in enumerate(states)):raise ValueError('invalid frontier record')
    for row in ex:
        if row['queue'] not in ('base','guided') or len(row['events'])>row['trials'] or sum(e['guard_probes'] for e in row['events'])>row['guard_trials']:raise ValueError('invalid expansion record')
        if row['events'] and row['goal'] is None:raise ValueError('action without goal')
        if row['goal'] is not None:
            choices={v['index']:v['features'] for v in row['alternatives']}
            if len(choices)!=len(row['alternatives']) or row['goal']['index'] not in choices or row['goal']['features']!=choices[row['goal']['index']] or row['goal']['baseline'] not in choices:raise ValueError('invalid goal selection')
        for e in row['events']:
            n=e['id']
            if n!=len(events) or e['probes']!=1 or type(e['guard_probes']) is not int or e['guard_probes']<0:raise ValueError('invalid action event')
            events[n]=(row,e)
            if e['status']=='offered':
                j=e['child']
                if type(j) is not int or not row['state']<j<len(states) or j in offered or states[j]['parent']!=row['state'] or states[j]['event']!=n:raise ValueError('invalid accepted lineage')
                if j in pop_order and pop_order[j]<=pop_order[row['state']]:raise ValueError('child popped before parent')
                offered.add(j)
            elif e['child'] is not None or e['status'] not in ('mismatch','guard_rejected','deduplicated','state_budget','interrupted'):raise ValueError('invalid rejected offer')
    if offered!=set(range(1,len(states))):raise ValueError('unlinked accepted states')
    counters=stats.get('action_guidance',{})
    if counters.get('trace_events')!=len(events) or counters.get('base_pops')!=sum(x['queue']=='base' for x in ex) or counters.get('guided_pops')!=sum(x['queue']=='guided' for x in ex):raise ValueError('frontier counters disagree')
    done=[x['state'] for x in ex if x['outcome']=='checked_completion']
    if done!=t['completed'] or len(done)!=stats['completed']:raise ValueError('completion mismatch')
    credited=set();credit_goals=set()
    if report['bundle'] is not None:
        P.verify_bundle(report['bundle'])
        for j in done:
            while states[j]['parent'] is not None:
                e=states[j]['event'];credited.add(e);j=states[j]['parent'];credit_goals.add(j)
    return events,popped,credited

def observations(training,feature):
    """Aggregate attempts and successful ancestry. Distinct task contexts,
    not repeated trials in one run, authorize a reward."""
    if feature not in FEATURES:raise ValueError('invalid feature')
    acts=defaultdict(lambda:dict(probes=0,guard_probes=0,offers=0,visited=0,credited=0,censored=0,sources=set()))
    goals=defaultdict(lambda:dict(selected=0,credited=0,probes=0,sources=set()))
    for row in training:
        task=Q.Task.from_data(row['task']);source=canonical((task.context.to_data(),sorted(task.available) if task.available is not None else list(range(len(task.context.assumptions)))))
        for item in row['runs']:
            r=item['report'];events,popped,credit=inspect_trace(r);credited_parents={events[i][0]['state'] for i in credit}
            for ex in (r.get('action_trace') or {}).get('expansions',()):
                if ex['goal'] is None:continue
                k=ex['goal']['features'][feature];v=goals[k];v['selected']+=1;v['credited']+=ex['state'] in credited_parents;v['probes']+=ex['trials']+ex['guard_trials']
                if ex['state'] in credited_parents:v['sources'].add(source)
            for i,(ex,e) in events.items():
                k=action_key(ex['goal']['features'][feature],e['action']);v=acts[k];v['probes']+=e['probes'];v['guard_probes']+=e['guard_probes']
                if e['status']=='offered':
                    v['offers']+=1;v['visited']+=e['child'] in popped;v['censored']+=e['child'] not in popped
                if i in credit:v['credited']+=1;v['sources'].add(source)
    def finalize(d):
        return [dict(key=k,**{a:(len(b) if a=='sources' else b) for a,b in v.items()}) for k,v in sorted(d.items())]
    return dict(actions=finalize(acts),goals=finalize(goals))

def fit_profile(g,obs,feature,weight,goal_weight):
    # Every nonzero reward has credit on checked completion lineages from
    # at least two distinct training contexts. Censored offers do not enter
    # the denominator. A low score means low observed credit, not falsity.
    def rewards(rows,denom):
        xs=[]
        for r in rows:
            if r['sources']>=2 and r['credited']:
                value=min(8,(8*r['credited'])//(r[denom]+1))
                if value:xs.append((r['key'],value))
        return sorted(xs,key=lambda x:(-x[1],x[0]))[:CAP]
    return profile(g,feature,weight,goal_weight,rewards(obs['actions'],'visited'),rewards(obs['goals'],'selected'))

def measured(task,g,limits,priority='primitive'):
    d=A.descriptor(task.context,task.targets,g,limits,task.available,priority,trace=True)
    return dict(descriptor=d,report=A.select(d))

def train(tasks,g,limits):
    return [dict(task=t.to_data(),runs=[measured(t,g,limits,p) for p in ('primitive','actions')]) for t in tasks]

def evidence(task,run,g,limits,priority='primitive',reproduce=False):
    d=A.descriptor(task.context,task.targets,g,limits,task.available,priority,trace=True)
    if run['descriptor']!=d or not A.verify_report(d,run['report']):raise ValueError('foreign action evidence')
    inspect_trace(run['report'])
    trace=run['report'].get('action_trace')
    if trace is not None:
        for i,row in enumerate(trace['expansions']):
            enabled=bool(g.action_guidance)
            if enabled:
                p=json.loads(g.action_guidance)
                if p['kind']=='agenda_decision_profile_v1':p=p['prior']
                if p['kind']=='agenda_joint_profile_v1':
                    from .joint_learning import mode_for
                    enabled=mode_for(task,p)[0]!='baseline'
            expected='guided' if enabled and (i+1)%FAIR!=0 else 'base'
            if row['queue']!=expected:raise ValueError('wrong exploration schedule')
    if reproduce and canonical(A.select(d))!=canonical(run['report']):raise ValueError('action trace replay differs')
    return True

def metrics(tasks,rows,limits):
    pos=[r['report'] for t,r in zip(tasks,rows) if t.positive];neg=[r['report'] for t,r in zip(tasks,rows) if not t.positive]
    proved=[r for r in pos if r['bundle'] is not None]
    def probes(r):
        s=r['stats'];return s['trials']+s['leaf_trials']+s.get('dispatch',{}).get('guard_trials',0)
    def ix(r):return sum(r['stats'].get('dispatch',{}).get(k,0) for k in ('indexed_features','index_lookups','closure_checks'))
    allr=pos+neg;completed=[r for r in allr if r['status']!='unresolved_budget']
    return dict(positive_total=len(pos),covered=len(proved),negative_proofs=sum(r['bundle'] is not None for r in neg),negative_open=sum(r['status']=='unresolved_budget' for r in neg),positive_open=sum(r['status']=='unresolved_budget' for r in pos),
        proof_work=sum(r['bundle']['costs']['work'] for r in proved),proof_information=sum(r['bundle']['costs']['information'] for r in proved),
        charged_probes=sum(map(probes,allr)),positive_probes=sum(map(probes,pos)),objective_probes=sum(map(probes,completed))+(len(allr)-len(completed))*(2*limits.trials+limits.leaf_trials),
        expanded=sum(r['stats']['expanded'] for r in allr),objective_expanded=sum(r['stats']['expanded'] for r in completed),index_work=sum(map(ix,allr)),objective_index=sum(map(ix,completed)),
        action_lookups=sum(r['stats'].get('action_guidance',{}).get('action_lookups',0) for r in allr),goal_lookups=sum(r['stats'].get('action_guidance',{}).get('goal_lookups',0) for r in allr))
def rank(m,p):
    return (m['negative_proofs'],m['positive_total']-m['covered'],m['negative_open'],m['proof_work'],m['proof_information'],m['objective_probes'],m['objective_expanded'],m['objective_index'],0 if p is None else len(p['actions'])+len(p['goals']))

def descriptor(g,training,validation,limits=Q.DEFAULT_LIMITS):
    if g.adaptive_policy or g.action_guidance or not g.agenda or not g.context_dispatch or limits.solutions!=1:raise ValueError('unmodified dispatched agenda required')
    Q.partitions(training,validation)
    if not any(t.positive for t in training) or not any(t.positive for t in validation):raise ValueError('positive tasks required')
    return canonical(dict(grammar=g.to_data(),training=[t.to_data() for t in training],validation=[t.to_data() for t in validation],limits=asdict(limits)))
def decode(data):
    from .synthesis import Grammar
    d=json.loads(data);g=Grammar.from_data(d['grammar']);tr=tuple(Q.Task.from_data(t) for t in d['training']);val=tuple(Q.Task.from_data(t) for t in d['validation']);lim=A.Limits(**d['limits'])
    if descriptor(g,tr,val,lim)!=data:raise ValueError('noncanonical action learning descriptor')
    return g,tr,val,lim

def candidates(g,obs):
    return [(name,None if f is None else fit_profile(g,obs[f],f,w,gw)) for name,f,w,gw in SPECS]
def apply(g,p):return replace(g,action_guidance='' if p is None else canonical(p))

class PolicySpace(S.Space):
    finite=True
    kind='validation-scored internal agenda guidance'
    def __init__(self,data):
        g,tr,val,lim=decode(data);self.training=train(tr,g,lim);self.observations={f:observations(self.training,f) for f in FEATURES}
        self.records=[]
        for name,p in candidates(g,self.observations):
            rows=[measured(t,apply(g,p),lim) for t in val]
            self.records.append(dict(name=name,profile=p,metrics=metrics(val,rows,lim),validation=rows))
        self.rows=tuple((i,rank(r['metrics'],r['profile'])) for i,r in enumerate(self.records))
    def __iter__(self):return iter(self.rows)
    def size(self):return len(self.rows)
@lru_cache(maxsize=2)
def policy_space(data):return PolicySpace(data)
def domain(data):return T.Node('dom_action_policies',T.wrap(data))
def select(data):
    from .evaluate import witness_term
    sp=policy_space(data);x=T.var('_action_policy');d=domain(data);pred=x[1][0]==0
    q=T.minimum(x,d,x[1],pred);score=T.fast(q)({})
    r=dict(query=R.encode(q),score=R.encode(score),training=sp.training,observations=sp.observations,records=sp.records,selected=None)
    if score is None:return dict(r,status='no_eligible_policy')
    w=T.exists(x,d,pred&(x[1]==T.wrap(score)));row=witness_term(w,{})['witness']
    return dict(r,status='minimum_in_recorded_policies',witness_query=R.encode(w),witness=R.encode(row),selected=sp.records[row[0]])
def verify(data,report,reproduce=False):
    g,tr,val,lim=decode(data)
    if len(report['training'])!=len(tr):raise ValueError('wrong training size')
    for t,row in zip(tr,report['training']):
        if row['task']!=t.to_data() or len(row['runs'])!=2:raise ValueError('foreign training task')
        for p,r in zip(('primitive','actions'),row['runs']):evidence(t,r,g,lim,p,reproduce)
    obs={f:observations(report['training'],f) for f in FEATURES}
    if canonical(obs)!=canonical(report['observations']):raise ValueError('forged action observations')
    cs=candidates(g,obs)
    if len(cs)!=len(report['records']):raise ValueError('wrong policy enumeration')
    for (name,p),r in zip(cs,report['records']):
        if name!=r['name'] or canonical(p)!=canonical(r['profile']) or len(r['validation'])!=len(val):raise ValueError('wrong learned candidate')
        for t,row in zip(val,r['validation']):evidence(t,row,apply(g,p),lim,reproduce=reproduce)
        if metrics(val,r['validation'],lim)!=r['metrics']:raise ValueError('forged validation counts')
    valid=[(rank(r['metrics'],r['profile']),i) for i,r in enumerate(report['records']) if not r['metrics']['negative_proofs']]
    if not valid:
        if report['status']!='no_eligible_policy' or report['selected'] is not None or R.decode(report['score']) is not None:raise ValueError('ineligible winner')
    else:
        score,i=min(valid)
        if report['status']!='minimum_in_recorded_policies' or not R.same(score,R.decode(report['score'])) or canonical(report['selected'])!=canonical(report['records'][i]):raise ValueError('wrong policy winner')
    if reproduce and canonical(select(data))!=canonical(report):raise ValueError('ordinary guidance query differs')
    return True

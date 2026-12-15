"""V137: live exact-prefix forks, paid pilots and evidence-gated purchase.

Only trusted live agenda objects are forkable. Portable evidence still
uses deterministic reconstruction and the original proof checker.
No branch proof or cache mutates the original; adoption returns a
checked completed branch instead of redoing the selected search.
"""
from collections import defaultdict
from dataclasses import asdict,replace
from copy import copy,deepcopy
from types import MappingProxyType
from . import incremental as I
from functools import lru_cache
import json
from . import decision as E,agenda as A,action_learning as W,joint_learning as J,strategy as Q,terms as T,reasoning as R,proofopt as P,spaces as S,dispatch as D
canonical=W.canonical
MODES=('skip','always','screen','gated','trial','gated_trial')
SUPPORT=2

class Horizon:
    def __init__(self,stop_at):self.stop_at=stop_at
    def stop(self,a):return a.expanded>=self.stop_at
    def choose(self,a,st,sid,resolved,i,*args):return i

def clone_index(ix,stats):
    x=copy(ix);x.stats=stats;x.paths=defaultdict(int,ix.paths);x.tokens=defaultdict(int,ix.tokens);return x

def clone_agenda(a):
    # Terms, checked Step objects, frozen contexts and certified definitions
    # are shared read-only. Every mutable search container has its own copy.
    b=copy(a)
    for name in ('facts','steps','scoped'):setattr(b,name,list(getattr(a,name)))
    b.call_records=deepcopy(a.call_records);b.intern=dict(a.intern);b.foot=dict(a.foot)
    b.idx=defaultdict(list,{k:list(v) for k,v in a.idx.items()});b.by_output=defaultdict(list,{k:list(v) for k,v in a.by_output.items()})
    b.defs=dict(a.defs);b.direct_done=set(a.direct_done);b.reasons=set(a.reasons)
    b.action_stats=deepcopy(a.action_stats);b.action_trace=None
    d=a.dispatcher
    if d is not None:
        x=copy(d);x.a=b;x.stats=dict(d.stats);x.guard_cache=dict(d.guard_cache);x.initial_tags=set(d.initial_tags)
        x.facts=defaultdict(lambda:D.Index(x.stats),{k:clone_index(v,x.stats) for k,v in d.facts.items()})
        x.outputs={k:clone_index(v,x.stats) for k,v in d.outputs.items()};b.dispatcher=x
    return b

def frame(a,st,sid,resolved,i,baseline,fs,base,guided,active,seen,states,gains,trace,event_id,chosen):
    b=clone_agenda(a);memo={};scope=I.current();shared=scope is not None and scope.shared
    def cs(s):
        if id(s) not in memo:
            if shared and isinstance(s.bindings,MappingProxyType):
                memo[id(s)]=s;scope.stats['shared_states']+=1;scope.stats['avoided_binding_entries']+=len(s.bindings)
            else:memo[id(s)]=A.State(s.goals,s.choices,dict(s.bindings),s.cost)
        return memo[id(s)]
    def heap(q):return [(*x[:-1],cs(x[-1])) for x in q]
    if shared:
        # Scheduler appends to these lists and mutates ONLY current popped
        # expansion row. Historical entries shared read-only.
        tr=dict(trace);tr['states']=list(trace['states']);tr['completed']=list(trace['completed'])
        tr['expansions']=list(trace['expansions'][:-1])+[deepcopy(trace['expansions'][-1])]
        scope.stats['shared_trace_rows']+=len(trace['states'])+len(trace['expansions'])-1
    else:tr=deepcopy(trace)
    bs=heap(base);gs=heap(guided)
    resume=dict(base=bs,guided=gs,active=set(active),seen=dict(seen),states=tr['states'],gains=list(gains),trace=tr,event_id=event_id,
        first=(cs(st),sid,dict(resolved),chosen,baseline,deepcopy(fs)))
    # Explicit structural cost descriptors, not elapsed-time estimates.
    copy_work=dict(heap_entries=len(bs)+len(gs),distinct_states=len(memo),bindings=sum(len(x.bindings) for x in memo.values()),
        historical_rows=len(tr['expansions']),proof_registers=len(b.facts),index_entries=sum(len(x.paths)+len(x.tokens) for x in (*b.dispatcher.facts.values(),*b.dispatcher.outputs.values())) if b.dispatcher else 0)
    return b,resume,copy_work

def finish(a,original_limits,data):
    a.archive=P.archive(a.context,a.steps)
    a.optimizer=P.Optimizer(a.archive,a.targets,a.available,limits=P.Limits(nodes=max(4096,original_limits.nodes*4)))
    a.rows=a.optimizer.rows;row=min(a.rows,key=lambda r:(r[1],r[0])) if a.rows else None
    stats=a.stats();partial=bool(stats['reasons'] or stats['archive']['reasons'])
    r=dict(objective='steps',score=None if row is None else row[1],stats=stats,archive=a.archive,calls=a.call_records,
        bundle=None if row is None else a.optimizer.bundle(row[0]),status=('unresolved_budget' if partial else 'no_plan_in_grammar') if row is None else ('proved_best_recorded' if partial else 'proved_minimum_in_archive'))
    A.verify_report(data,r);return r

def continue_fork(data,args,snap,option,q):
    a,st,sid,resolved,i,baseline,fs,*rest=args
    chosen=i if option=='incumbent' else snap['alternative']
    b,resume,copy_work=frame(*args,chosen)
    c=E.counters(a);l=b.limits
    b.limits=replace(l,trials=min(l.trials,c['trials']+q.trials),states=min(l.states,c['generated']+q.states),nodes=min(l.nodes,c['nodes']+q.nodes))
    if b.dispatcher:b.dispatcher.guard_budget=min(b.dispatcher.guard_budget,c['guard_trials']+q.guard_trials)
    b.decision_controller=Horizon(b.expanded+q.expansions-1)
    try:W.search(b,resume)
    except S.SearchIncomplete:
        if not b.reasons:b.reasons.add('concrete_search_budget')
    r=finish(b,l,data);end=E.counters(b);delta={k:end[k]-c[k] for k in c};delta['expanded']+=1
    branch=dict(option=option,snapshot_sha256=E.digest(snap),quota=asdict(q),report=r,counts=end,continuation=delta,prefix_probes=E.charge(c),continuation_probes=E.charge(delta))
    E.check_branch(dict(snapshot=snap,descriptor=data),branch,q)
    return branch,copy_work

def pure_mask(ix,t):
    if ix is None:return 0,0
    scope=I.current()
    if scope is not None and scope.cached:
        # Index identities differ between isolated branches, and each add
        # increments generation even for a repeated ID. Exact syntax key.
        return scope.memo('rigid_mask',(ix,ix.generation,canonical(R.encode(t))),lambda:_pure_mask(ix,t,scope))
    return _pure_mask(ix,t,scope)

def _pure_mask(ix,t,scope=None):
    mask=ix.all;n=0
    for p,v in D.features(t):
        n+=1;mask &= ~(ix.paths.get(p,0)&~ix.tokens.get((p,v),0))
        if not mask:break
    if scope is not None:scope.stats["actual_feature_checks"]+=n
    return mask.bit_count(),n

def opportunity(a,resolved,i,j):
    """Screen by shared unresolved bindings and rigid-support upper bounds.
    No unification, proof or cache insertion. Account feature work separately.
    A broad rigid mask does not establish actual support.
    """
    def one(k):
        t=resolved[k];m=A.metas(t);others=set().union(*(A.metas(x) for z,x in resolved.items() if z!=k))
        f,n=pure_mask(a.dispatcher.facts.get(t.op),t)
        o,q=pure_mask(a.dispatcher.outputs.get(t.op),t)
        return dict(shared=len(m&others),metas=len(m),fact_upper=f,call_upper=o,feature_checks=n+q)
    x,y=one(i),one(j)
    # A goal with shared holes and narrower nonempty leaf support can
    # potentially transmit useful bindings earlier. This is a hint only.
    promising=y['shared']>0 and y['fact_upper']>0 and (y['shared']>x['shared'] or (x['fact_upper']>0 and y['fact_upper']<x['fact_upper']))
    key=canonical((min(len(resolved),3),resolved[i].op,resolved[j].op,min(x['shared'],2),min(y['shared'],2),
        min(x['fact_upper'],4),min(y['fact_upper'],4),min(x['call_upper'],4),min(y['call_upper'],4)))
    return dict(incumbent=x,alternative=y,promising=promising,key=key,feature_checks=x['feature_checks']+y['feature_checks'])

def allocate(a,q):
    c=E.counters(a);l=a.limits
    left=dict(trials=l.trials-c['trials'],guard_trials=a.dispatcher.guard_budget-c['guard_trials'],states=l.states-c['generated'],nodes=l.nodes-c['nodes'])
    if any(v<2 for v in left.values()):return None
    return E.Quota(**{k:min(getattr(q,k),v//2) for k,v in left.items()},expansions=q.expansions)

def branch_pick(branches):
    from .evaluate import witness_term
    rows=[]
    for i,b in enumerate(branches):
        p=b['report']['bundle']
        if p is not None:rows.append((i,(p['costs']['work'],p['costs']['information'],b['continuation_probes'],i)))
    if not rows:return None
    x=T.var('_fork');d=T.wrap(tuple(rows));q=T.minimum(x,d,x[1]);score=T.fast(q)({})
    w=T.exists(x,d,x[1]==T.wrap(score));r=witness_term(w,{})['witness']
    return dict(index=r[0],query=R.encode(q),score=R.encode(score),witness_query=R.encode(w),witness=R.encode(r))

class Control:
    def __init__(self,data,q,mode='diagnostic',routes=(),min_pop=E.MIN_POP):
        self.data=data;self.q=q;self.mode=mode;self.routes=set(routes);self.min_pop=min_pop
        self.done=False;self.snap=None;self.branches=[];self.copy_work=[];self.screen=None;self.pick=None;self.reason=None;self.allocated=None;self.adopted=False
    def start(self,a):pass
    def stop(self,a):return False
    def choose(self,a,st,sid,resolved,i,baseline,fs,base,guided,active,seen,states,gains,trace,event_id):
        if self.done or self.mode=='skip' or a.expanded<self.min_pop or len(resolved)<2:return i
        j=E.alternative(st,resolved,i)
        if j is None:return i
        self.done=True
        self.screen=opportunity(a,resolved,i,j)
        keys=E.decision_keys(a,st,resolved,i,j,fs)
        self.screen['context_key']=canonical((self.screen['key'],keys['context']))
        if (self.mode=='screen' and not self.screen['promising']) or (self.mode=='gated' and self.screen['key'] not in self.routes) or (self.mode=='gated_trial' and self.screen['context_key'] not in self.routes):
            self.reason='abstained';return i
        q=self.q if self.mode=='diagnostic' else allocate(a,self.q)
        if q is None:self.reason='insufficient_budget';return i
        self.allocated=asdict(q)
        args=(a,st,sid,resolved,i,baseline,fs,base,guided,active,seen,states,gains,trace,event_id)
        snapshot_args=(a,st,sid,resolved,i,j,keys,base,guided,active,seen,states,gains,trace,event_id)
        self.snap=E.snapshot(*snapshot_args)
        for option in (('alternative',) if self.mode in ('trial','gated_trial') else ('incumbent','alternative')):
            b,w=continue_fork(self.data,args,self.snap,option,q)
            self.branches.append(b);self.copy_work.append(w)
            if canonical(E.snapshot(*snapshot_args))!=canonical(self.snap):raise ValueError('fork mutated original prefix')
        self.pick=branch_pick(self.branches)
        if self.mode=='diagnostic':self.reason='measured';return i
        if self.pick is not None:
            # Do not execute the winning branch again. Stop the original and
            # return its already checked result through the experiment API.
            self.adopted=True;self.reason='adopted';a.reasons.add('fork_adopted');raise S.SearchIncomplete('adopt completed fork')
        # Neither fork discharged the original obligation. Continue original
        # state, with all pilot consumption reserved/charged externally.
        c=charges(self.branches);l=a.limits
        a.limits=replace(l,trials=l.trials-c['trials'],states=l.states-c['generated'],nodes=l.nodes-c['nodes'])
        a.dispatcher.guard_budget-=c['guard_trials'];self.reason='charged_fallback';return i

def charges(branches):
    return {k:sum(b['continuation'][k] for b in branches) for k in ('trials','guard_trials','leaf_trials','generated','expanded','nodes')}

def run(data,q=E.Quota(),mode='diagnostic',routes=(),min_pop=E.MIN_POP):
    if mode not in (*MODES,'diagnostic'):raise ValueError('unknown fork mode')
    c=Control(data,q,mode,routes,min_pop)
    r,counts=E.execute(data,c)
    pilots=charges(c.branches)
    if c.adopted:
        selected=c.branches[c.pick['index']]['report'];prefix=c.snap['counters']
        totals={k:prefix[k]+pilots[k] for k in pilots}
        # Prefix count includes the popped decision; each fork count includes
        # its processing. Charge the one pop once plus each processing.
        totals['expanded']-=1
    else:
        selected=r;totals={k:counts[k]+pilots[k] for k in pilots}
    if mode!='diagnostic':
        lim=json.loads(data)['limits']
        if any(totals[k]>lim[v] for k,v in [('trials','trials'),('guard_trials','trials'),('leaf_trials','leaf_trials'),('generated','states'),('nodes','nodes')]):raise ValueError('aggregate online resource envelope exceeded')
    return dict(descriptor=data,mode=mode,routes=list(sorted(routes)),min_pop=min_pop,quota=asdict(q),
        snapshot=c.snap,snapshot_sha256=None if c.snap is None else E.digest(c.snap),screen=c.screen,allocated=c.allocated,
        branches=c.branches,copy_work=c.copy_work,decision=c.pick,reason=c.reason or 'not_reached',adopted=c.adopted,
        original_report=r,original_counts=counts,report=selected,charged=totals,charged_probes=E.charge(totals),
        prefix_replay_avoided=sum(b['prefix_probes'] for b in c.branches))

def verify(record,reproduce=False):
    d=record['descriptor'];q=E.Quota(**record['quota']);E.check_counts(record['original_report'],record['original_counts'])
    A.verify_report(d,record['original_report']);A.verify_report(d,record['report'])
    snap=record['snapshot'];bs=record['branches']
    if snap is None:
        if bs or record['snapshot_sha256'] is not None or record['adopted']:raise ValueError('bad absent fork')
    else:
        options=('alternative',) if record['mode'] in ('trial','gated_trial') else ('incumbent','alternative')
        if E.digest(snap)!=record['snapshot_sha256'] or len(bs)!=len(options):raise ValueError('bad fork digest')
        for option,b in zip(options,bs):
            if b['option']!=option or b['snapshot_sha256']!=record['snapshot_sha256'] or b['quota']!=record['allocated']:raise ValueError('bad fork linkage')
            A.verify_report(d,b['report']);E.check_branch(dict(snapshot=snap,descriptor=d),b,E.Quota(**record['allocated']))
    pick=branch_pick(bs)
    if canonical(pick)!=canonical(record['decision']):raise ValueError('wrong fork choice')
    if record['adopted'] and (pick is None or record['mode']=='diagnostic'):raise ValueError('invalid adoption')
    p=charges(bs);c=snap['counters'] if record['adopted'] else record['original_counts']
    total={k:c[k]+p[k] for k in p}
    if record['adopted']:total['expanded']-=1
    if record['charged']!=total or record['charged_probes']!=E.charge(total) or record['prefix_replay_avoided']!=sum(b['prefix_probes'] for b in bs):raise ValueError('bad total charge')
    if canonical(record['report'])!=canonical(bs[pick['index']]['report'] if record['adopted'] else record['original_report']):raise ValueError('wrong selected result')
    if record['mode']!='diagnostic':
        lim=json.loads(d)['limits']
        if any(total[k]>lim[v] for k,v in [('trials','trials'),('guard_trials','trials'),('leaf_trials','leaf_trials'),('generated','states'),('nodes','nodes')]):raise ValueError('aggregate resource envelope exceeded')
    if reproduce and canonical(record)!=canonical(run(d,q,record['mode'],record['routes'],record['min_pop'])):raise ValueError('live fork replay differs')
    return True

def compare_historical(old,new):
    cap=old['capture']
    if canonical(cap['snapshot'])!=canonical(new['snapshot']) or canonical(cap['baseline'])!=canonical(new['original_report']) or canonical(old['branches'])!=canonical(new['branches']):raise ValueError('live fork differs from V136 replay')
    return True

def fit(tasks,baseline,always,feature='key'):
    table=defaultdict(lambda:dict(wins=0,losses=0,uncertain=0,ties=0,sources=set(),delta=0,negative_proofs=0))
    for t,b,r in zip(tasks,baseline,always):
        if r['screen'] is None:continue
        c=table[r['screen'][feature]];x=b['report']['bundle'];y=r['report']['bundle']
        same=x is not None and y is not None and (x['costs']['work'],x['costs']['information'])==(y['costs']['work'],y['costs']['information'])
        c['negative_proofs']+=not t.positive and y is not None
        if not same:c['uncertain']+=1;continue
        delta=b['charged_probes']-r['charged_probes'];c['delta']+=delta
        c['wins']+=delta>0;c['losses']+=delta<0;c['ties']+=delta==0
        if delta>0:c['sources'].add(canonical((t.context.to_data(),t.available)))
    return [dict(key=k,**{n:(len(v) if n=='sources' else v) for n,v in c.items()}) for k,c in sorted(table.items())]

def admit(table):return [r['key'] for r in table if r['sources']>=SUPPORT and not(r['losses'] or r['uncertain'] or r['negative_proofs'])]

def metrics(tasks,rows,lim):
    pos=[r for t,r in zip(tasks,rows) if t.positive];neg=[r for t,r in zip(tasks,rows) if not t.positive];proved=[r for r in pos if r['report']['bundle'] is not None]
    allr=pos+neg;complete=[r for r in allr if r['report']['status']!='unresolved_budget']
    return dict(positive_total=len(pos),covered=len(proved),negative_proofs=sum(r['report']['bundle'] is not None for r in neg),
        negative_open=sum(r['report']['status']=='unresolved_budget' for r in neg),proof_work=sum(r['report']['bundle']['costs']['work'] for r in proved),
        proof_information=sum(r['report']['bundle']['costs']['information'] for r in proved),
        charged_probes=sum(r['charged_probes'] for r in allr),positive_probes=sum(r['charged_probes'] for r in pos),
        objective_probes=sum(r['charged_probes'] for r in complete)+(len(allr)-len(complete))*(2*lim.trials+lim.leaf_trials),
        experiments=sum(bool(r['branches']) for r in allr),adopted=sum(r['adopted'] for r in allr),fallbacks=sum(r['reason']=='charged_fallback' for r in allr),
        screen_checks=sum(r['screen']['feature_checks'] for r in allr if r['screen'] is not None),prefix_replay_avoided=sum(r['prefix_replay_avoided'] for r in allr))

def rank(m):return (m['negative_proofs'],m['positive_total']-m['covered'],m['negative_open'],m['proof_work'],m['proof_information'],m['objective_probes'],m['experiments'],m['screen_checks'])

def select_records(records):
    from .evaluate import witness_term
    rows=tuple((i,rank(r['metrics'])) for i,r in enumerate(records) if not r['metrics']['negative_proofs'])
    if not rows:return None
    x=T.var('_purchase_policy');d=T.wrap(rows);q=T.minimum(x,d,x[1]);s=T.fast(q)({})
    w=T.exists(x,d,x[1]==T.wrap(s));row=witness_term(w,{})['witness']
    return dict(query=R.encode(q),score=R.encode(s),witness_query=R.encode(w),witness=R.encode(row),index=row[0],name=records[row[0]]['mode'])

def purchase_policy(g,prior,q,mode='skip',routes=()):
    p=dict(kind='agenda_fork_purchase_v1',grammar_key=Q.grammar_key(g),prior=prior,quota=asdict(q),mode=mode,routes=sorted(routes))
    validate_policy(g,p);return p

def validate_policy(g,p):
    if type(p) is not dict or set(p)!=set(('kind','grammar_key','prior','quota','mode','routes')) or p['kind']!='agenda_fork_purchase_v1' or p['grammar_key']!=Q.grammar_key(g):raise ValueError('foreign fork purchase policy')
    if g.action_guidance or g.adaptive_policy or not g.agenda or not g.context_dispatch:raise ValueError('purchase runner requires unconfigured dispatched grammar')
    if p['prior'].get('kind')!='agenda_joint_profile_v1':raise ValueError('V135 prior required')
    W.validate_profile(g,canonical(p['prior']));E.Quota(**p['quota'])
    r=p['routes']
    if p['mode'] not in MODES or type(r) is not list or len(r)>512 or any(type(k) is not str or len(k)>8192 for k in r) or r!=sorted(set(r)) or (p['mode'] not in ('gated','gated_trial') and r):raise ValueError('invalid purchase routes')
    return p

def run_policy(task,g,p,lim=Q.DEFAULT_LIMITS):
    """Explicit bounded purchase runner; does not replace ordinary Agenda."""
    p=validate_policy(g,p)
    return run(E.probe_descriptor(task,g,p['prior'],lim),E.Quota(**p['quota']),p['mode'],p['routes'])

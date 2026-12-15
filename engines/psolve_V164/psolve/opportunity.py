"""V138: bounded rolling experiment acquisition on actual agenda pops.

The diagnostic counterfactuals do not influence the incumbent frontier.
A purchased trial is charged, and only its checked primitive archive may
be imported. No speculative bindings, guard cache or frontier are merged.
"""
from collections import defaultdict
from dataclasses import asdict,replace
import json
from . import fork as F,decision as E,agenda as A,action_learning as W,strategy as Q,terms as T,reasoning as R,proofopt as P,obligations as O,spaces as S
canonical=F.canonical
MAX_SITES=6; MAX_POP=24; MAX_ALTERNATIVES=2; MAX_PURCHASES=2; WINDOW=6; SUPPORT=2
MODES=('skip','v137','screen_fixed','screen_adaptive','screen_reuse','learned_fixed','learned_adaptive','learned_reuse')
CHARGE_KEYS=('trials','guard_trials','leaf_trials','generated','expanded','nodes')
CAPS=(('trials','trials'),('guard_trials','trials'),('leaf_trials','leaf_trials'),('generated','states'),('nodes','nodes'))

def minimum(rows):
    """Ordinary finite minimum and witness, index as explicit stable tie."""
    if not rows:return None
    from .evaluate import witness_term
    x=T.var('_experiment_opportunity');d=T.wrap(tuple(rows))
    q=T.minimum(x,d,x[1]);score=T.fast(q)({})
    w=T.exists(x,d,x[1]==T.wrap(score));row=witness_term(w,{})['witness']
    return dict(index=row[0],query=R.encode(q),score=R.encode(score),witness_query=R.encode(w),witness=R.encode(row))

def opportunities(a,st,resolved,i,fs):
    """Compare distinct pending goals, bounded by the actual finite set.

    Transmission incidences and rigid support bounds are structural hints,
    not confirmed unification or entropy. Retain the V137 alternative as
    one candidate; the best distinct structural alternative is the other.
    """
    allrows=[];metas={k:A.metas(t) for k,t in resolved.items()}
    for j,t in resolved.items():
        if j==i or R.same(t,resolved[i]) or any(R.same(t,resolved[r['index']]) for r in allrows):continue
        screen=F.opportunity(a,resolved,i,j);keys=E.decision_keys(a,st,resolved,i,j,fs)
        y=screen['alternative'];x=screen['incumbent']
        transmission=sum(len(metas[j]&m) for k,m in metas.items() if k!=j)
        incumbent_transmission=sum(len(metas[i]&m) for k,m in metas.items() if k!=i)
        width=y['fact_upper']+y['call_upper']
        # Width is a bound on index-level candidates, not a lower bound on
        # proof work. More transmission and fewer supported offers is a hint.
        rank=(-transmission,max(1,width),-y['fact_upper'],j)
        key=canonical((screen['key'],keys['context'],min(transmission,4),min(incumbent_transmission,4)))
        allrows.append(dict(index=j,keys=keys,screen=screen,transmission=transmission,incumbent_transmission=incumbent_transmission,
            width=width,rank=list(rank),key=key))
    if not allrows:return [],0,0
    rows=sorted(allrows,key=lambda x:x['rank']);prior=E.alternative(st,resolved,i)
    # Goal terms equivalent to the V137 alternative share one option.
    first=next((x for x in allrows if R.same(resolved[x['index']],resolved[prior])),rows[0])
    picked=[first]+[x for x in rows if x is not first][:MAX_ALTERNATIVES-1]
    return picked,sum(x['screen']['feature_checks'] for x in allrows),len(allrows)

class AdaptiveHorizon:
    """One continuation, stopped only at expansion boundaries.

    No past work is replayed. Observe strict improvement of the minimum
    pending count among newly offered states, or new checked DAG nodes.
    This is a progress proxy; a temporarily flat branch can still succeed.
    """
    def __init__(self,a,q,pending,adaptive):
        self.start=a.expanded;self.end=a.expanded+q.expansions-1;self.adaptive=adaptive
        self.floor=pending;self.cursor=a.generated;self.nodes=len(a.steps);self.last=0;self.checks=[];self.reason='search_ended'
    def choose(self,a,st,sid,resolved,i,*args):return i
    def stop(self,a):
        elapsed=a.expanded-self.start+1
        if a.expanded>=self.end:self.reason='hard_horizon';return True
        if not self.adaptive or elapsed-self.last<WINDOW:return False
        new=a.action_trace['states'][self.cursor:]
        floor=min([self.floor]+[s['base'][2] for s in new]);nodes=len(a.steps)
        progress=floor<self.floor or nodes>self.nodes
        self.checks.append(dict(expansions=elapsed,new_states=len(new),old_floor=self.floor,pending_floor=floor,
            new_nodes=nodes-self.nodes,progress=progress))
        self.floor=floor;self.nodes=nodes;self.cursor=a.generated;self.last=elapsed
        if not progress:self.reason='stalled_proxy';return True
        return False

def pilot(data,args,snap,q,adaptive):
    a,st,sid,resolved,i,baseline,fs,*_=args
    b,resume,work=F.frame(*args,snap['alternative'])
    c=E.counters(a);l=b.limits
    b.limits=replace(l,trials=min(l.trials,c['trials']+q.trials),states=min(l.states,c['generated']+q.states),nodes=min(l.nodes,c['nodes']+q.nodes))
    b.dispatcher.guard_budget=min(b.dispatcher.guard_budget,c['guard_trials']+q.guard_trials)
    horizon=AdaptiveHorizon(b,q,len(resolved),adaptive);b.decision_controller=horizon
    try:W.search(b,resume)
    except S.SearchIncomplete:
        if not b.reasons:b.reasons.add('concrete_search_budget')
    r=F.finish(b,l,data);end=E.counters(b);delta={k:end[k]-c[k] for k in c};delta['expanded']+=1
    branch=dict(option='alternative',snapshot_sha256=E.digest(snap),quota=asdict(q),report=r,counts=end,continuation=delta,
                prefix_probes=E.charge(c),continuation_probes=E.charge(delta))
    E.check_branch(dict(snapshot=snap,descriptor=data),branch,q)
    return dict(branch=branch,adaptive=adaptive,horizon=horizon.reason,observations=horizon.checks,copy_work=work)

def verified_merge(data,a,result):
    """Recheck a strict original-context DAG suffix before append.

    Branch and incumbent share exactly this prefix. No proof is accepted
    from a foreign context, inaccessible root or speculative state. Import
    only primitive steps (not call records/cache/frontier); original append
    checks them again. Node work is conservatively charged twice if copied.
    """
    r=result['branch']['report'];A.verify_report(data,r)
    if r['bundle'] is not None:raise ValueError('completed branch should be adopted, not imported')
    ctx,ss,facts=P.decode_archive(r['archive']);n=len(a.steps)
    if ctx.to_data()!=a.context.to_data() or list(r['archive']['steps'][:n])!=[s.to_data() for s in a.steps] or len(ss)<n:
        raise ValueError('partial archive prefix mismatch')
    if len(ss)-n!=result['branch']['continuation']['nodes']:raise ValueError('partial suffix count mismatch')
    out=[]
    for k,s in enumerate(ss[n:],n):
        if len(a.steps)>=a.limits.nodes:break
        # The fresh branch suffix has unique step tokens relative to this
        # prefix. No id remapping necessary; reject rather than guess.
        j=a.append(s)
        if j!=a.n+k or not R.same(a.facts[j],facts[j]):raise ValueError('partial archive identity mismatch')
        out.append(s.to_data())
    return dict(start=n,steps=out,count=len(out))

def choose_candidate(candidates,mode,routes):
    rows=[]
    for k,c in enumerate(candidates):
        if mode.startswith('learned'):
            ev=routes.get(c['key'])
            if ev is None:continue
            rank=(-ev['min_gain'],ev['max_cost'],*c['rank'],k)
        elif mode.startswith('screen'):
            if not c['screen']['promising']:continue
            rank=(*c['rank'],k)
        else:raise ValueError('unknown opportunity policy')
        rows.append((k,rank))
    return minimum(rows)

class Controller:
    def __init__(self,data,q,mode,routes=()):
        self.data=data;self.q=q;self.mode=mode;self.routes={r['key']:r for r in routes}
        self.sites=[];self.purchases=[];self.adopted=False
    def start(self,a):pass
    def stop(self,a):return False
    def select(self,candidates):return choose_candidate(candidates,self.mode,self.routes)
    def choose(self,a,st,sid,resolved,i,baseline,fs,base,guided,active,seen,states,gains,trace,event_id):
        if a.expanded<E.MIN_POP or a.expanded>MAX_POP or len(self.sites)>=MAX_SITES or len(resolved)<2:return i
        if self.mode!='diagnostic' and len(self.purchases)>=MAX_PURCHASES:return i
        cand,checks,count=opportunities(a,st,resolved,i,fs)
        if not cand:return i
        site=dict(pop=a.expanded,state=sid,incumbent=i,candidates=cand,feature_checks=checks,alternative_count=count,
                  choice=None,reason='observed',pilots=[])
        self.sites.append(site)
        q=F.allocate(a,self.q)
        if q is None:site['reason']='insufficient_budget';return i
        if self.mode=='diagnostic':indices=range(len(cand))
        else:
            site['choice']=self.select(cand)
            if site['choice'] is None:site['reason']='deferred';return i
            indices=[site['choice']['index']]
        args=(a,st,sid,resolved,i,baseline,fs,base,guided,active,seen,states,gains,trace,event_id)
        for k in indices:
            c=cand[k];snap_args=(a,st,sid,resolved,i,c['index'],c['keys'],base,guided,active,seen,states,gains,trace,event_id)
            snap=E.snapshot(*snap_args)
            for adaptive in ((False,True) if self.mode=='diagnostic' else (self.mode.endswith(('adaptive','reuse')),)):
                b=pilot(self.data,args,snap,q,adaptive);b.update(candidate=k,prefix=snap['counters'],snapshot_sha256=E.digest(snap),merge=None)
                site['pilots'].append(b)
                if canonical(E.snapshot(*snap_args))!=canonical(snap):raise ValueError('pilot mutated incumbent')
                if self.mode=='diagnostic':continue
                self.purchases.append(b)
                if b['branch']['report']['bundle'] is not None:
                    site['reason']='adopted';self.adopted=True;a.reasons.add('opportunity_adopted');raise S.SearchIncomplete('adopt completed trial')
                # Charge failed pilot before allowing original to advance.
                d=b['branch']['continuation'];l=a.limits
                a.limits=replace(l,trials=l.trials-d['trials'],states=l.states-d['generated'],nodes=l.nodes-d['nodes'])
                a.dispatcher.guard_budget-=d['guard_trials']
                if self.mode.endswith('reuse'):b['merge']=verified_merge(self.data,a,b)
                site['reason']='charged_fallback'
        return i

def totals(counts,pilots,adopted):
    out={k:counts[k]+sum(b['branch']['continuation'][k] for b in pilots) for k in CHARGE_KEYS}
    if adopted:out['expanded']-=1
    return out

def enforce(d,c):
    lim=json.loads(d)['limits']
    if any(c[k]>lim[v] for k,v in CAPS):raise ValueError('aggregate acquisition limits exceeded')

def run(data,q=E.Quota(),mode='diagnostic',routes=(),prior_routes=()):
    if mode in ('skip','v137'):
        r=F.run(data,q,'skip' if mode=='skip' else 'gated_trial',prior_routes if mode=='v137' else ())
        return dict(mode=mode,legacy=r)
    if mode not in (*MODES,'diagnostic'):raise ValueError('invalid opportunity mode')
    if mode.startswith('learned'):validate_routes(routes)
    elif routes:raise ValueError('nonlearned modes have no routes')
    ctrl=Controller(data,q,mode,routes)
    return execute_controller(data,q,mode,routes,ctrl)

def execute_controller(data,q,mode,routes,ctrl):
    original,c=E.execute(data,ctrl)
    pilots=[p for s in ctrl.sites for p in s['pilots']]
    if ctrl.adopted:
        selected=pilots[-1]['branch']['report'];charge=totals(pilots[-1]['prefix'],pilots,True)
    else:selected=original;charge=totals(c,pilots,False)
    if mode!='diagnostic':enforce(data,charge)
    return dict(mode=mode,descriptor=data,quota=asdict(q),routes=list(routes),sites=ctrl.sites,adopted=ctrl.adopted,
        report=selected,original_report=original,original_counts=c,charged=charge,charged_probes=E.charge(charge))

def effect(row,p):
    b=row['original_report']['bundle'];v=p['branch']['report']['bundle']
    comparable=b is not None and v is not None and all(b['costs'][k]==v['costs'][k] for k in ('work','information'))
    cost=p['branch']['prefix_probes']+p['branch']['continuation_probes']
    return dict(comparable=comparable,gain=E.charge(row['original_counts'])-cost if comparable else None,cost=cost)

def fit(tasks,diagnostics,adaptive):
    c=defaultdict(lambda:dict(wins=0,losses=0,ties=0,uncertain=0,negative_proofs=0,sources=set(),gains=[],costs=[]))
    for t,row in zip(tasks,diagnostics):
        for site in row['sites']:
            for p in site['pilots']:
                if p['adaptive']!=adaptive:continue
                k=site['candidates'][p['candidate']]['key'];v=c[k];e=effect(row,p)
                v['negative_proofs']+=not t.positive and p['branch']['report']['bundle'] is not None
                if not e['comparable']:v['uncertain']+=1;continue
                gain=e['gain'];v['gains'].append(gain);v['costs'].append(e['cost'])
                v['wins']+=gain>0;v['losses']+=gain<0;v['ties']+=gain==0
                if gain>0:v['sources'].add(canonical((t.context.to_data(),t.available)))
    return [dict(key=k,wins=v['wins'],losses=v['losses'],ties=v['ties'],uncertain=v['uncertain'],negative_proofs=v['negative_proofs'],
                 sources=len(v['sources']),min_gain=min(v['gains']) if v['gains'] else None,max_cost=max(v['costs']) if v['costs'] else None) for k,v in sorted(c.items())]

def admit(table):
    return [dict(key=r['key'],min_gain=r['min_gain'],max_cost=r['max_cost']) for r in table if r['sources']>=SUPPORT and r['min_gain'] is not None and r['min_gain']>0 and not(r['losses'] or r['uncertain'] or r['negative_proofs'])]

def validate_routes(routes):
    if type(routes) not in (list,tuple) or len(routes)>512:raise ValueError('invalid experiment routes')
    keys=[]
    for r in routes:
        if type(r) is not dict or set(r)!=set(('key','min_gain','max_cost')) or type(r['key']) is not str or len(r['key'])>16384 or any(type(r[k]) is not int or r[k]<=0 for k in ('min_gain','max_cost')):raise ValueError('invalid route')
        keys.append(r['key'])
    if keys!=sorted(set(keys)):raise ValueError('noncanonical routes')
    return True

def verify(row,reproduce=False):
    if row['mode'] in ('skip','v137'):
        r=row['legacy'];F.verify(r,reproduce)
        if r['mode']!=('skip' if row['mode']=='skip' else 'gated_trial'):raise ValueError('wrong legacy control')
        return True
    d=row['descriptor'];q=E.Quota(**row['quota']);m=row['mode'];routes=row['routes']
    A.verify_report(d,row['report']);A.verify_report(d,row['original_report']);E.check_counts(row['original_report'],row['original_counts'])
    pilots=[];sites=row['sites'];previous=0
    if len(sites)>MAX_SITES:raise ValueError('too many observed sites')
    for s in sites:
        if not previous<s['pop']<=MAX_POP or s['pop']<E.MIN_POP or not 1<=len(s['candidates'])<=MAX_ALTERNATIVES:raise ValueError('bad site')
        previous=s['pop']
        if s['choice'] is not None and canonical(s['choice'])!=canonical(choose_candidate(s['candidates'],m,{a['key']:a for a in routes})):raise ValueError('wrong acquisition ranking')
        for p in s['pilots']:
            b=p['branch'];A.verify_report(d,b['report']);E.check_branch(dict(snapshot=dict(counters=p['prefix']),descriptor=d),b,E.Quota(**b['quota']))
            if b['snapshot_sha256']!=p['snapshot_sha256'] or not 0<=p['candidate']<len(s['candidates']) or p['prefix']['expanded']!=s['pop']:raise ValueError('wrong branch linkage')
            if p['merge'] is not None:
                merge=p['merge'];start=merge['start'];n=merge['count']
                if not m.endswith('reuse') or b['report']['bundle'] is not None or start!=p['prefix']['nodes'] or n!=len(merge['steps']) or n>b['continuation']['nodes'] or merge['steps']!=b['report']['archive']['steps'][start:start+n] or merge['steps']!=row['original_report']['archive']['steps'][start:start+n]:raise ValueError('foreign partial import')
            pilots.append(p)
    if m!='diagnostic' and len(pilots)>MAX_PURCHASES:raise ValueError('too many purchases')
    if row['adopted'] and (m=='diagnostic' or not pilots or pilots[-1]['branch']['report']['bundle'] is None):raise ValueError('invalid adoption')
    c=pilots[-1]['prefix'] if row['adopted'] else row['original_counts'];charge=totals(c,pilots,row['adopted'])
    if charge!=row['charged'] or E.charge(charge)!=row['charged_probes']:raise ValueError('invalid aggregate charge')
    if canonical(row['report'])!=canonical(pilots[-1]['branch']['report'] if row['adopted'] else row['original_report']):raise ValueError('wrong selected report')
    if m!='diagnostic':enforce(d,charge)
    if reproduce and canonical(row)!=canonical(run(d,q,m,routes)):raise ValueError('opportunity replay discrepancy')
    return True

def view(row):
    if 'legacy' in row:
        r=row['legacy']
        return dict(report=r['report'],charged_probes=r['charged_probes'],experiments=int(bool(r['branches'])),adopted=int(r['adopted']),
            fallbacks=int(r['reason']=='charged_fallback'),screen_checks=0 if r['screen'] is None else r['screen']['feature_checks'],sites=int(r['screen'] is not None),
            deferred=int(r['reason']=='abstained'),later=0,stalls=0,imported=0,alternatives=0)
    s=row['sites'];ps=[p for x in s for p in x['pilots']]
    return dict(report=row['report'],charged_probes=row['charged_probes'],experiments=len(ps),adopted=int(row['adopted']),
        fallbacks=sum(x['reason']=='charged_fallback' for x in s),screen_checks=sum(x['feature_checks'] for x in s),sites=len(s),
        deferred=sum(x['reason']=='deferred' for x in s),later=sum(bool(x['pilots']) for x in s[1:]),stalls=sum(p['horizon']=='stalled_proxy' for p in ps),
        imported=sum(p['merge']['count'] for p in ps if p['merge'] is not None),alternatives=sum(x['alternative_count'] for x in s))

def metrics(tasks,rows,lim):
    r=[view(x) for x in rows];pos=[a for t,a in zip(tasks,r) if t.positive];neg=[a for t,a in zip(tasks,r) if not t.positive];proved=[a for a in pos if a['report']['bundle'] is not None]
    complete=[a for a in r if a['report']['status']!='unresolved_budget']
    m=dict(positive_total=len(pos),covered=len(proved),negative_proofs=sum(a['report']['bundle'] is not None for a in neg),
        negative_open=sum(a['report']['status']=='unresolved_budget' for a in neg),proof_work=sum(a['report']['bundle']['costs']['work'] for a in proved),
        proof_information=sum(a['report']['bundle']['costs']['information'] for a in proved),charged_probes=sum(a['charged_probes'] for a in r),
        positive_probes=sum(a['charged_probes'] for a in pos),objective_probes=sum(a['charged_probes'] for a in complete)+(len(r)-len(complete))*(2*lim.trials+lim.leaf_trials))
    m.update({k:sum(a[k] for a in r) for k in ('experiments','adopted','fallbacks','screen_checks','sites','deferred','later','stalls','imported','alternatives')});return m

def policy(g,prior,quota,mode,routes=(),prior_routes=()):
    p=dict(kind='agenda_rolling_purchase_v1',grammar_key=Q.grammar_key(g),prior=prior,quota=asdict(quota),mode=mode,routes=list(routes),prior_routes=list(prior_routes))
    validate_policy(g,p);return p

def validate_policy(g,p):
    if type(p) is not dict or set(p)!=set(('kind','grammar_key','prior','quota','mode','routes','prior_routes')) or p['kind']!='agenda_rolling_purchase_v1' or p['grammar_key']!=Q.grammar_key(g) or p['mode'] not in MODES:raise ValueError('foreign opportunity policy')
    F.purchase_policy(g,p['prior'],E.Quota(**p['quota']),'gated_trial',p['prior_routes'])
    validate_routes(p['routes'])
    if not p['mode'].startswith('learned') and p['routes']:raise ValueError('unexpected routes')
    return p

def run_policy(task,g,p,lim=Q.DEFAULT_LIMITS):
    p=validate_policy(g,p)
    return run(E.probe_descriptor(task,g,p['prior'],lim),E.Quota(**p['quota']),p['mode'],p['routes'],p['prior_routes'])

"""V138 supplementary prospective site reservation.

A per-context learned ordinal is a conservative reservation policy, not
clairvoyant access to future states. Unknown contexts keep rolling
admission. Fit exclusively from diagnostic training observations.
"""
import json
from collections import defaultdict
from . import opportunity as U,fork as F,decision as E,strategy as Q,reasoning as R,terms as T
canonical=U.canonical
MODES=('skip','v137','learned_fixed','reserved_fixed')

def fit(tasks,diagnostics,routes):
    U.validate_routes(routes);by=defaultdict(list);rr={r['key']:r for r in routes}
    for t,r in zip(tasks,diagnostics):by[Q.key(t,'context')].append((t,r))
    records=[]
    for key,rows in sorted(by.items()):
        sources=len({canonical((t.context.to_data(),t.available)) for t,_ in rows})
        scores=[]
        for ordinal in range(U.MAX_SITES):
            gains=[];costs=[]
            for t,r in rows:
                if not t.positive or ordinal>=len(r['sites']):break
                s=r['sites'][ordinal];choice=U.choose_candidate(s['candidates'],'learned_fixed',rr)
                if choice is None:break
                p=next((p for p in s['pilots'] if not p['adaptive'] and p['candidate']==choice['index']),None)
                if p is None:break
                e=U.effect(r,p)
                if not e['comparable'] or e['gain']<=0:break
                gains.append(e['gain']);costs.append(e['cost'])
            if len(gains)==len(rows) and sources>=U.SUPPORT:
                scores.append(dict(ordinal=ordinal,min_gain=min(gains),max_cost=max(costs),sources=sources))
        pick=U.minimum([(i,(-s['min_gain'],s['max_cost'],s['ordinal'])) for i,s in enumerate(scores)])
        records.append(dict(key=key,sources=sources,options=scores,decision=pick))
    return records

def admit(records):
    return [dict(key=r['key'],**r['options'][r['decision']['index']]) for r in records if r['decision'] is not None]

def validate_plans(plans):
    if type(plans) is not list or len(plans)>512:raise ValueError('invalid reservation table')
    keys=[]
    for r in plans:
        if type(r) is not dict or set(r)!=set(('key','ordinal','min_gain','max_cost','sources')) or type(r['key']) is not str or len(r['key'])>4096 or type(r['ordinal']) is not int or not 0<=r['ordinal']<U.MAX_SITES or any(type(r[k]) is not int or r[k]<1 for k in ('min_gain','max_cost','sources')) or r['sources']<U.SUPPORT:raise ValueError('invalid reservation')
        keys.append(r['key'])
    if keys!=sorted(set(keys)):raise ValueError('noncanonical reservations')
    return plans

class ReservedControl(U.Controller):
    def __init__(self,data,q,routes,ordinal):
        super().__init__(data,q,'learned_fixed',routes);self.ordinal=ordinal
    def select(self,candidates):
        if len(self.sites)-1<self.ordinal:return None
        return super().select(candidates)

def policy(g,prior,q,mode,routes,prior_routes,plans):
    if mode not in MODES:raise ValueError('invalid reservation mode')
    base=U.policy(g,prior,q,'learned_fixed' if mode=='reserved_fixed' else mode,routes if mode in ('learned_fixed','reserved_fixed') else [],prior_routes)
    return dict(kind='agenda_reserved_purchase_v1',mode=mode,base=base,plans=list(plans) if mode=='reserved_fixed' else [])

def validate_policy(g,p):
    if type(p) is not dict or set(p)!=set(('kind','mode','base','plans')) or p['kind']!='agenda_reserved_purchase_v1' or p['mode'] not in MODES:raise ValueError('foreign reservation policy')
    U.validate_policy(g,p['base']);validate_plans(p['plans'])
    if p['base']['mode']!=('learned_fixed' if p['mode']=='reserved_fixed' else p['mode']) or (p['mode']!='reserved_fixed' and p['plans']):raise ValueError('reservation policy mismatch')
    return p

def run(task,g,p,lim=Q.DEFAULT_LIMITS):
    p=validate_policy(g,p);b=p['base'];key=Q.key(task,'context')
    plan=next((a for a in p['plans'] if key==a['key']),None)
    if p['mode']=='reserved_fixed' and plan is not None:
        q=E.Quota(**b['quota']);d=E.probe_descriptor(task,g,b['prior'],lim)
        r=U.execute_controller(d,q,'learned_fixed',b['routes'],ReservedControl(d,q,b['routes'],plan['ordinal']))
    else:r=U.run_policy(task,g,b,lim)
    return dict(mode=p['mode'],key=key,reservation=plan,run=r)

def verify(task,g,p,lim,row,reproduce=False):
    U.verify(row['run'])
    plan=next((a for a in p['plans'] if Q.key(task,'context')==a['key']),None)
    if row['mode']!=p['mode'] or row['key']!=Q.key(task,'context') or plan!=row['reservation']:raise ValueError('wrong reservation context')
    if plan is not None:
        if any(s['pilots'] for s in row['run']['sites'][:plan['ordinal']]):raise ValueError('purchased before reserved site')
    if reproduce and canonical(row)!=canonical(run(task,g,p,lim)):raise ValueError('reservation replay mismatch')
    return True

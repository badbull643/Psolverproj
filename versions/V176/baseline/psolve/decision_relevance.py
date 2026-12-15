"""V169: explicit finite decision-relevant acquisition over TWO fixed names.

This is a conservative local test of whether the dispatched actions differ
under the given menu, not a proof of expected value, global necessity, or
causal utility of information. All search/restart costs are charged elsewhere.
"""
from . import trajectory_preferences as A, preference_learning as L, terms as T

def dispatched(runtime, policy, prior, rows, state):
    rows=L.validated_rows(rows,4,(2,))
    guard,task,best,branch=A.evaluate(runtime,policy,rows,state)
    fallback=None
    if len(best)>1:
        fallback,chosen=L.choose(runtime,prior,[r for r in rows if r[0] in best])
    else:chosen=next(iter(best))
    return dict(guard_task=guard,term_task=task,fallback_task=fallback,best=sorted(best),chosen=chosen,branch=branch)

def inspect(runtime,candidate,uniform,prior,frame):
    rows=frame['rows'];state=frame['state']
    c=dispatched(runtime,candidate,prior,rows,state);u=dispatched(runtime,uniform,prior,rows,state)
    # A distinct minimizer set alone is not a decision change. Same actual
    # dispatch means no single-action contrast between these frozen policies.
    distinct=c['best']!=u['best'] and c['chosen']!=u['chosen']
    if c['chosen']!=u['chosen'] and c['best']==u['best']:raise ValueError('inconsistent common fallback')
    return dict(index=frame['index'],band=frame['band'],candidate=c,uniform=u,disagreement=distinct)

def select(runtime,inspections,mode):
    """First eligible menu per predeclared quarter via a finite T minimum.
    No counterfactual result is accessed at selection time."""
    if mode not in ('target','band'):raise ValueError('mode')
    rows=tuple((q['index'],q['band'],q['disagreement']) for q in inspections)
    x=T.var('_menu');offers=T.param('_menus')
    out=[]
    for band in range(4):
        cond=(x[1]==band) & ((x[2]==True) if mode=='target' else (x[2]==x[2]))
        pool=[r for r in rows if r[1]==band and (mode=='band' or r[2])]
        if not pool:continue
        task,i=runtime.term(T.minimum(x,offers,x[0],cond),{'_menus':rows})
        if i!=min(r[0] for r in pool):raise ValueError('foreign query choice')
        out.append(dict(index=i,band=band,task=task))
    return out

def request(frame,inspection,mode):
    if frame['index']!=inspection['index'] or frame['band']!=inspection['band']:raise ValueError('menu mismatch')
    c,u=(inspection[k]['chosen'] for k in ('candidate','uniform'))
    ids={r[0] for r in frame['rows']}
    if not {c,u,frame['chosen']}<=ids:raise ValueError('foreign action')
    if inspection['disagreement']:
        if c==u:raise ValueError('inconsistent disagreement')
        pair=[c,u]
    elif mode=='band':
        if c!=u:raise ValueError('unmatched decision')
        pair=[u,min(ids-{u})]
    else:raise ValueError('irrelevant target')
    return dict(pair=pair,forks=sorted(set(pair)-{frame['chosen']}),direct=inspection['disagreement'])

def enough(records,crossings):
    """Outcome-direction-neutral stopping rule; strict direct comparisons at
    >=2 surveyed crossing trajectories, >=4 total direct strict pairs."""
    strict=[r for r in records if r['direct'] and r['strict']]
    cases=sorted({r['case'] for r in strict}&set(crossings))
    return len(strict)>=4 and len(cases)>=2

"""V144: evidence-priced purchase of typed construction-name portfolios.

A finite ordinary T decision selects only measured prior portfolio options.
Predictions are not proof. The primitive fallback is always retained by
purchased portfolios, and no name gains proof authority.
"""
from . import terms as T,reasoning as R,compose_agenda as A,symbolic_control as M
from .evaluate import witness_term

SYNTAX_OPS=('eq','ne','lt','le','and','or','not','add','sub','mul','mod','abs','forall','exists','member')
MODES=('coarse','arity','syntax')

def features(contexts):
    """No task identity or parameter values. Mixed cohort features use -1."""
    def one(c):
        if c.mode=='universal':
            arity=len(c.shape.names);signature=('universal','forall','exists',False)
            terminal=c.shape.terminal
        else:
            arity=2;signature=('fiber',c.outer_q,c.inner_q,c.inner_q=='exists')
            terminal=c.terminal
        ops={x.op for x in T.walk(terminal)}
        return signature+(arity,)+tuple(int(o in ops) for o in SYNTAX_OPS)
    vs=[one(c) for c in contexts]
    if not vs or any(v[:4]!=vs[0][:4] for v in vs):raise ValueError('heterogeneous signature group')
    return tuple(a[0] if all(x==a[0] for x in a) else -1 for a in zip(*vs))

def _minimum(x,d,metric,allowed=True):
    q=T.minimum(x,d,metric,allowed);v=T.fast(q)({})
    w=T.exists(x,d,T.wrap(allowed)&(metric==T.wrap(v)));hit=witness_term(w,{})
    if v is None:
        assert not hit['value']
    else:assert hit['value']
    return dict(query=R.encode(q),value=R.encode(v),witness_query=R.encode(w),witness=R.encode(hit.get('witness')))

def rank_outcomes(outcomes):
    quality=sorted(set(tuple(s['score']) for s in outcomes if s['score'] is not None))
    return [dict(s,rank=(quality.index(tuple(s['score'])) if s['score'] is not None else len(quality)+1)) for s in outcomes]

def simulate(traces,arms,policy,quantum,cap,table_rows):
    """Counterfactual round-robin on recorded independent prefixes only.
    Charge every consumed candidate trial, every opened literal table.
    No extrapolation beyond a measured prefix, even if cap remains."""
    a=M.RoundRobinAllocation(policy,arms,quantum);positions=[0]*len(arms);opened=set();stop='trial_cutoff'
    while a.spent<cap:
        i=a.choose()
        if i is None:stop='retained_agendas_exhausted';break
        if i==-1:stop='policy_pause';break
        seq=traces[arms[i]]
        if positions[i]>=len(seq):stop='prefix_censored';break
        s=seq[positions[i]]
        if a.spent+s['consumed']>cap:stop='partial_slice_censored';break
        positions[i]+=1;opened.add(i);a.update(i,s)
    return dict(score=M.score(a.best),spent=a.spent,setup_rows=len(opened)*table_rows,
                opened=[arms[i] for i in sorted(opened)],positions=positions,stop=stop,
                decisions=a.decisions)

def purchase(feature,records,portfolios,mode,fee):
    """Nearest compatible structural profiles, then exact ordinary min.
    Loss is ordinal within each prior case. Predicted cost = observed trials
    plus explicit heuristic fee per optional lane, not elapsed work theorem."""
    if mode not in MODES or type(fee) is not int or fee<0:raise ValueError('invalid acquisition policy')
    if not portfolios or any(not p or p[0]!='primitive' or len(set(p))!=len(p) for p in portfolios):raise ValueError('primitive fallback required')
    # Profiles match exact root/mode and quantified signature. Among them,
    # select nearest according to chosen structural feature family.
    prior_rows=tuple((i,tuple(z['feature'])) for i,z in enumerate(records))
    k={'coarse':4,'arity':5,'syntax':len(feature)}[mode]
    x=T.var('_prior');j=T.var('_feature');d=T.wrap(prior_rows)
    compatible=T.forall(j,T.integers(0,3),x[1][j]==T.wrap(feature)[j])
    distance=T.total(j,T.integers(4,k-1),T.if_(x[1][j]==T.wrap(feature)[j],0,1)) if k>4 else T.wrap(0)
    near=_minimum(x,d,distance,compatible)
    best=R.decode(near['value'])
    if best is None:
        return dict(feature=R.encode(feature),mode=mode,fee=fee,neighbors=[],distance=near,selected=len(portfolios)-1,reason='unseen_signature_fallback')
    q=T.setof(x,d,compatible&(distance==best));matched=T.fast(q)({})
    ids=tuple(sorted(r[0] for r in matched))
    ledger=[]
    for i in ids:
        for p,o in enumerate(records[i]['outcomes']):
            if o['stop'] in ('prefix_censored','partial_slice_censored'):
                # Do not use an incomplete prefix as evidence of a cheap
                # completed policy. Rank it below all observed complete
                # outcomes. The real consumed work remains visible.
                loss=o['rank']+len(portfolios)+1
            else:loss=o['rank']
            ledger.append((i,p,loss,o['spent'],o['setup_rows'],len(portfolios[p])-1))
    # All non-censored profiles are measurements, not predicted truth.
    a=T.var('_purchase');r=T.var('_costrow');D=T.wrap(tuple(ledger));choices=T.integers(0,len(portfolios)-1)
    def total(col):return T.total(r,D,r[col],r[1]==a)
    metric=T.wrap((total(2),total(3)+fee*total(5),total(4),total(5),a))
    decision=_minimum(a,choices,metric);selected=R.decode(decision['witness'])
    return dict(feature=R.encode(feature),mode=mode,fee=fee,neighbors=list(ids),distance=near,
                neighbor_query=R.encode(q),ledger=R.encode(tuple(ledger)),decision=decision,selected=selected,reason='prior_portfolio_minimum')

def verify_purchase(rec,records,portfolios):
    if purchase(R.decode(rec['feature']),records,portfolios,rec['mode'],rec['fee'])!=rec:raise ValueError('purchase replay mismatch')
    return True

def calibrate(records,portfolios,modes,fees):
    """Leave-one-prior-group-out calibration; no held-out records admitted."""
    candidates=[]
    for mode in modes:
        for fee in fees:
            decisions=[];loss=spent=setup=0
            for i,z in enumerate(records):
                prior=records[:i]+records[i+1:]
                d=purchase(tuple(z['feature']),prior,portfolios,mode,fee)
                o=z['outcomes'][d['selected']]
                loss+=o['rank']+(len(portfolios)+1 if o['stop'] in ('prefix_censored','partial_slice_censored') else 0)
                spent+=o['spent'];setup+=o['setup_rows'];decisions.append(d)
            candidates.append(dict(mode=mode,fee=fee,loss=loss,spent=spent,setup_rows=setup,decisions=decisions))
    x=T.var('_model');domain=T.wrap(tuple((i,v['loss'],v['spent'],v['setup_rows']) for i,v in enumerate(candidates)))
    metric=T.wrap((x[1],x[2],x[3],x[0]));decision=_minimum(x,domain,metric)
    ix=R.decode(decision['witness'])[0]
    return dict(candidates=candidates,decision=decision,selected=ix,mode=candidates[ix]['mode'],fee=candidates[ix]['fee'])

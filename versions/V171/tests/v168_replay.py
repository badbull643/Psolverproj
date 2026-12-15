"""Post-run independent finite model audit and certificate replay.
Optional exact full counterfactual prefix reproduction; no frozen files changed.
"""
import itertools,json,sys,time
from fractions import Fraction
from collections import Counter
from psolve import trajectory_preferences as A,typed_preferences as N,scoped_preferences as S,outcome_learning as O,preference_learning as L,reasoning as R,bound_composition as B,costed_bounds as C
from v168_experiment import ROOT,PROTOCOL,data,check,run,names,read

def rr(k):return read(ROOT/(k+'.json'))
def main(prefix=False):
    start=time.monotonic();m=rr('measured_preferences');h=rr('contrast_preferences');a=rr('acquisition');s=rr('summary')
    ns=names();prior,scoped=ns['V163'],ns['V166'];n,u,deployed=rr('candidate_policy'),rr('uniform_policy'),rr('frozen_policy')
    assert n==a['name'] and u==a['unconditional']
    certs=decisions=proxy=rp=ext=reruns=0;counts=Counter()
    def literal(e,r):return L.literal(e,r)
    def rootkey(keys,r):return tuple(literal(e,r) for e in keys)
    def best_model(n,x):
        g,l,r=A.read_name(n)
        return (l,'left') if g is None or literal(g[0],x)<=g[1] else (r,'right')
    def pickprior(rows):return min(rows,key=lambda r:L.key_for(L.read_name(prior)[2],r))[0]
    def scoped_best(kind,rows):
        ks,st=S.read_name(scoped)[kind];p={q for pair,ss in st if len(ss)>=S.MIN_STATES for q in (pair,pair[::-1])}
        typed=[(*r,S.role(kind,r[0])) for r in rows]
        b=sorted(y[0] for y in typed if not any((x[4],y[4]) in p and rootkey(ks,x)<rootkey(ks,y) for x in typed))
        return b
    def verify(z):
        nonlocal certs,decisions,proxy
        d=data(z['case']);v,_=check('root',d,z['certificate']);assert v==z['verified'] and v['certificate']
        certs+=1;proxy+=C.metrics({},v['replay']);assert z['paid']<=z['cap']
        for q in z['stats']['decisions']:
            decisions+=1;counts[z['arm']]+=1;rows=q['rows'];kind=q['context']['kind']
            if q.get('forced'):assert q['chosen'] in {r[0] for r in rows};continue
            if z['arm'] in ('V168','candidate','uniform') and kind=='joint_evidence':
                ctx=q['context'];x=[ctx['size'],ctx['lower'],ctx['checked_upper'],ctx['provisional_upper'],q['paid'],q['remaining'],z['cap'],len(rows)]
                assert x==q['state'];nn={'V168':deployed,'candidate':n,'uniform':u}[z['arm']];key,br=best_model(nn,x)
                b=sorted(r[0] for r in rows if literal(key,r)==min(literal(key,t) for t in rows))
                assert b==q['preferred'] and q['branch']==br and q['policy']==nn['name']
                assert bool(q['guard_task'])==(A.read_name(nn)[0] is not None)
            elif z['arm'] in ('V168','candidate','uniform','V166','extra_budget_V166'):
                b=scoped_best(kind,rows);assert b==q['preferred']
            else:assert q['chosen']==pickprior(rows);continue
            assert bool(q['fallback_task'])==(len(b)>1)
            assert q['chosen']==pickprior([r for r in rows if r[0] in b])
    def replay(z,cap=0,forced=None):
        nonlocal reruns,rp,ext
        if not prefix:return
        q=run(z['case'],'measure',prior,prior,scoped,data(z['case']),z['cap'],capture=cap,intervention=forced,measuring=True)
        for k in ('verified','paid','nodes','case_binding','certificate','checkpoints','intervened'):
            assert B.canonical(q[k])==B.canonical(z[k]),k
        assert q['stats']['decisions']==z['stats']['decisions']
        reruns+=1;rp+=q['paid'];ext+=q['external_replay_proxy']
    def rederive(m):
        labels=[];ties=[]
        for g in m['groups']:
            base=rr(g['base']);verify(base);replay(base,cap=PROTOCOL['capture'])
            assert base['checkpoints']==[x['checkpoint'] for x in g['checkpoints']]
            bands=[q['band'] for q in base['checkpoints']];assert len(set(bands))==len(bands)<=4
            for q in base['checkpoints']:
                assert q['band']==min(3,4*(g['cap']-q['remaining'])//g['cap'])
            for f in g['checkpoints']:
                q=f['checkpoint'];assert q['state']==list(A.state(q['rows'],q['context'],q['prefix_paid'],q['remaining'],g['cap']))
                alts=[]
                for p in f['alternatives']:
                    z=rr(p);verify(z);alts.append(z);replay(z,forced=dict(q,forced=z['intervened']['chosen']))
                ls,ts=O.labels(q,base,alts);ls=A.attach(ls,q,g['case'],g['cap'])
                assert ls==f['labels'] and ts==f['ties'];labels+=ls;ties+=ts
        assert labels==m['labels'] and ties==m['ties']
        return labels
    v=rr('validation_preferences');lab=rederive(m);valid=rederive(v);held=rederive(h);pairs=O.validate_labels(lab);xs=tuple(tuple(d['state']) for d in lab)
    exprs=A.action_grammar();eventids={e['id'] for e in a['task_events']}
    assert len(exprs)==len(a['component_evidence'])
    for e,z in zip(exprs,a['component_evidence']):
        assert R.decode(z['expression'])==e and z['task'] in eventids
        assert z['signs']==[(literal(e,x)>literal(e,y))-(literal(e,x)<literal(e,y)) for x,y,_,_ in pairs]
    # Independent direct literal exhaustive model rank using cached distinct
    # subsets. No T sign matrix or T candidate scores used.
    cache={}
    def rank(ids):
        ids=tuple(sorted(ids))
        if ids in cache:return cache[ids]
        def loss(e):
            fail=[pairs[i] for i in ids if literal(e,pairs[i][0])>=literal(e,pairs[i][1])]
            return sum(p[2] for p in fail),sum(p[3] for p in fail),len(fail),sum(literal(e,pairs[i][0])==literal(e,pairs[i][1]) for i in ids)
        val=min((*loss(e),L.complexity(e),i) for i,e in enumerate(exprs));cache[ids]=val;return val
    every=frozenset(range(len(pairs)));base=rank(every)
    scores=[(*base[:4],0,base[4],-1,-1,base[-1],-1)]
    assert list(base)==a['unconditional_score']
    assert A.read_name(u)==(None,exprs[base[-1]],None)
    pos=eligible=0;guards={}
    for gi,e in enumerate(A.state_grammar()):
        vals=sorted({literal(e,x) for x in xs})
        for ki,(x,y) in enumerate(zip(vals,vals[1:])):
            cut=(Fraction(x)+Fraction(y))/2
            ids=frozenset(i for i,x in enumerate(xs) if literal(e,x)<=cut);other=every-ids
            cs=[len({lab[i]['case'] for i in z}) for z in (ids,other)]
            rec=a['predicate_evidence'][pos];pos+=1
            assert rec['task'] in eventids and R.decode(rec['expression'])==e and R.decode(rec['cut'])==cut
            cross=sorted({lab[i]['case'] for i in ids}&{lab[i]['case'] for i in other})
            assert rec['left']==sorted(ids) and rec['case_counts']==cs and rec['crossing_cases']==cross and rec['eligible']==(len(cross)>=2)
            if len(cross)<2:continue
            eligible+=1;l,r=rank(ids),rank(other)
            score=(*tuple(l[i]+r[i] for i in range(4)),1,L.complexity(e)+l[4]+r[4],gi,ki,l[-1],r[-1])
            scores.append(score);guards[(gi,ki)]=(e,cut)
    assert pos==a['predicates'] and eligible==a['eligible_predicates']
    for q in a['leaf_evidence']:
        assert q['task'] in eventids and list(rank(q['indices']))==q['score']
    score=min(scores);assert list(score)==a['score'] and a['task'] in eventids
    assert len(cache)==a['ranked_subsets']
    if score[4]==0:assert n==u
    else:
        gi,ki,i,j=score[-4:];assert A.read_name(n)==(guards[(gi,ki)],exprs[i],exprs[j])
    def loss(nn,ds):
        score=[0]*4
        for d in ds:
            key,_=best_model(nn,d['state']);x,y=literal(key,d['winner']),literal(key,d['loser'])
            if x>=y:score[0]+=d['gap_loss'];score[1]+=d['work_loss'];score[2]+=1
            if x==y:score[3]+=1
        return score
    left={d['case'] for d in valid if best_model(n,d['state'])[1]=='left'}
    right={d['case'] for d in valid if best_model(n,d['state'])[1]=='right'}
    cv,uv=loss(n,valid),loss(u,valid);reasons=[]
    if A.read_name(n)[0] is None:reasons.append('no_training_split')
    if len(left&right)<2:reasons.append('insufficient_validation_crossings')
    if not cv<uv:reasons.append('no_strict_validation_loss_improvement')
    if any(loss(n,[d for d in valid if d['case']==k])[0]>loss(u,[d for d in valid if d['case']==k])[0] for k in left|right):
        reasons.append('validation_case_gap_loss_regression')
    gate=rr('validation_gate');assert gate['candidate']==cv and gate['uniform']==uv and gate['support']['crossing_cases']==sorted(left&right)
    assert gate['reasons']==reasons and gate['accepted']==(not reasons) and deployed==(u if reasons else n)
    assert loss(deployed,held)==s['contrast']['V168'] and loss(n,held)==s['contrast']['candidate'] and loss(u,held)==s['contrast']['uniform']
    extra=0
    for case in PROTOCOL['transfer']:
        for arm in PROTOCOL['arms']:
            z=rr(case+'_'+arm);verify(z)
            if arm=='extra_budget_V166':extra+=z['cap']-PROTOCOL['work_cap']
    assert extra==m['cost']['entire_restart_proxy']+v['cost']['entire_restart_proxy']
    rel=rr('relabeling')
    for z in rel['trials']:
        key,br=best_model(n,z['state']);rows=z['rows']
        def bs(rs):return sorted(r[0] for r in rs if literal(key,r)==min(literal(key,t) for t in rs))
        if 'scaled' in z:
            new=z['scaled'];assert new==[[r[0],3*r[1],7*r[2],11*r[3]] for r in rows]
            for e in exprs:
                for i,j in itertools.combinations(range(len(rows)),2):
                    a1,b1=literal(e,rows[i]),literal(e,rows[j]);c1,d1=literal(e,new[i]),literal(e,new[j])
                    assert (a1>b1)-(a1<b1)==(c1>d1)-(c1<d1)
            assert bs(rows)==z['best']==bs(new)==z['mapped'] and br==z['branch']
        else:
            inv={b:a for a,b in z['mapping']};new=z['renamed']
            assert bs(rows)==z['best']==sorted(inv[i] for i in bs(new))==z['mapped'] and br==z['branch']
    out=dict(checked_certificates=certs,checked_decisions=decisions,decisions_by_arm=dict(counts),
        checked_components=len(exprs),checked_predicates=pos,eligible_predicates=eligible,ranked_leaf_candidates=len(cache)*len(exprs),
        checked_relabel_trials=len(rel['trials']),train_strict=len(lab),validation_strict=len(valid),validation_crossing=sorted(left&right),validation_accepted=not reasons,contrast_strict=len(held),
        independently_replayed_proof_proxy=proxy,prefix_replayed_runs=reruns,prefix_replay_paid=rp,
        prefix_replay_external_proxy=ext,extra_allocated_proxy=extra,wall_seconds=time.monotonic()-start)
    (ROOT/'replay_summary.json').write_text(json.dumps(out,indent=1,sort_keys=True)+'\n');print(json.dumps(out,indent=1,sort_keys=True))
if __name__=='__main__':main('--prefix-replay' in sys.argv)

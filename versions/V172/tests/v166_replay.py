"""Post-run independent literal audit, with optional full prefix reproduction.
No modifications to the frozen experiment or its original outputs."""
import itertools,json,time,sys
from collections import Counter,defaultdict
from pathlib import Path
from psolve import scoped_preferences as S,typed_preferences as N,preference_learning as L,outcome_learning as O,reasoning as R,bound_composition as B
from v166_experiment import ROOT,PROTOCOL,spec,check,run,names,read

def rr(k):return read(ROOT/(k+'.json'))
def main(prefix=False):
    start=time.monotonic();m=rr('measured_preferences');a=rr('acquisition');n=rr('frozen_policy');s=rr('summary')
    ns=names();prior=ns['V163'];scopes=S.read_name(n);assert a['name']==n
    original=read('runs/v164_development/measured_preferences.json')
    labels=[S.annotate(d,'joint_evidence') for d in original['labels']];ties=[];certs=0;deferred=0;checked_decisions=0;verified_proxy=0
    replay_runs=0;replay_paid=0;replay_ext=0;counts=Counter()
    def verify(z):
        nonlocal certs,deferred,verified_proxy
        mode,data=spec(z['label']);assert mode==z['mode']
        v,_=check(mode,data,z['certificate']);assert v==z['verified']
        certs+=v['certificate'];deferred+=not v['certificate'];verified_proxy+=z['external_replay_proxy']
        assert z['paid']<=PROTOCOL['work_cap']
    def replay(z,data,cap=0,forced=None):
        nonlocal replay_runs,replay_paid,replay_ext
        if not prefix:return
        q=run(z['label'],'measure',prior,prior,data,capture=cap,intervention=forced,measuring=True)
        for k in ('verified','paid','nodes','case_binding','certificate','checkpoints','intervened'):
            assert B.canonical(q[k])==B.canonical(z[k]),k
        assert q['stats']['decisions']==z['stats']['decisions']
        replay_runs+=1;replay_paid+=q['paid'];replay_ext+=q['external_replay_proxy']
    def literal(ks,r):return tuple(L.literal(e,r) for e in ks)
    # Independent implementation of supported-pair filtering; compare
    # explicit missing comparisons, survivor sets and actual fallback.
    def expected(kind,rows,guard):
        ks,st=scopes[kind];allowed=set()
        if ks is not None:
            for p,ss in st:
                if len(set(ss))>=2:allowed.update([p,p[::-1]])
            if not guard:allowed={(a,b) for a in S.ROLES[kind] for b in S.ROLES[kind]}
        best=sorted(b[0] for b in rows if not any((a[4],b[4]) in allowed and literal(ks,a)<literal(ks,b) for a in rows))
        unknown=[[a[0],b[0],a[4],b[4]] for a,b in itertools.combinations(rows,2) if (a[4],b[4]) not in allowed]
        return best,unknown
    def verify_decisions(z):
        nonlocal checked_decisions
        for d in z['stats']['decisions']:
            checked_decisions+=1;counts[z['arm']]+=1;rows=d['rows']
            assert d['chosen'] in [r[0] for r in rows]
            if d.get('forced'):continue
            if z['arm'].startswith('V166'):
                kind=d['context']['kind'];typed=[[*r,S.role(kind,r[0])] for r in rows];assert typed==d['typed_offers']
                best,u=expected(kind,typed,z['arm']=='V166')
                assert best==d['preferred'] and u==d['unsupported']
                if len(best)>1:
                    assert d['fallback_task'] and min([r for r in rows if r[0] in best],key=lambda r:L.key_for(L.read_name(prior)[2],r))[0]==d['chosen']
                else:assert d['fallback_task'] is None and best[0]==d['chosen']
            elif z['arm']=='V165':
                ks=N.read_name(ns['V165']);v=min(literal(ks,r) for r in rows)
                best=sorted(r[0] for r in rows if literal(ks,r)==v)
                assert d['preferred']==best and d['chosen']==min(best)
            else:assert min(rows,key=lambda r:L.key_for(L.read_name(prior)[2],r))[0]==d['chosen']
    for label in PROTOCOL['new_training']:
        data=spec(label);base=rr(label+'_baseline');verify(base);verify_decisions(base);replay(base,data,cap=PROTOCOL['capture'])
        assert base['checkpoints']==[x['checkpoint'] for x in m['groups'][label]]
        for g in m['groups'][label]:
            q=g['checkpoint'];alts=[]
            for p in g['alternatives']:
                z=rr(p);verify(z);verify_decisions(z);alts.append(z)
                replay(z,data,forced=dict(q,forced=z['intervened']['chosen']))
            ls,ts=O.labels(q,base,alts);ls=[S.annotate(d,q['context']['kind']) for d in ls]
            assert ls==g['labels'] and ts==g['ties'];labels.extend(ls);ties.extend(ts)
    assert labels==m['labels'] and ties==m['new_ties']
    # Independent enumerator: direct literal evaluation of EVERY admitted
    # composition, rather than the T sign matrix.
    exprs=tuple(e for e in L.grammar(4,(2,)) if N.check(e)['ok'])
    comps=0;effects=0;eventids={e['id'] for e in a['task_events']}
    for k in S.KINDS:
        ls=[d for d in labels if d['kind']==k];q=a['scopes'][k]['acquisition'];ks,st=scopes[k]
        obs=defaultdict(set)
        for d in ls:obs[tuple(sorted((d['winner_role'],d['loser_role'])))].add(d['signature'])
        assert st==tuple((p,tuple(sorted(ss))) for p,ss in sorted(obs.items()))
        if not ls:
            assert ks is None and q['name'] is None;continue
        pairs=O.validate_labels(ls)
        assert len(q['component_evidence'])==len(exprs)
        for e,z in zip(exprs,q['component_evidence']):
            assert R.decode(z['expression'])==e and z['task'] in eventids
            assert z['signs']==[(L.literal(e,x)>L.literal(e,y))-(L.literal(e,x)<L.literal(e,y)) for x,y,_,_ in pairs]
            effects+=1
        def rank(i,j):
            es=(exprs[i],) if j<0 else (exprs[i],exprs[j])
            fail=[p for p in pairs if literal(es,p[0])>=literal(es,p[1])]
            return (sum(p[2] for p in fail),sum(p[3] for p in fail),len(fail),sum(literal(es,x)==literal(es,y) for x,y,_,_ in pairs),
                    sum(L.complexity(e) for e in es),i,j)
        score=min(rank(i,j) for i in range(len(exprs)) for j in (-1,*range(len(exprs))) if j!=i)
        i,j=score[-2:]
        assert list(score)==q['score'] and ks==((exprs[i],) if j<0 else (exprs[i],exprs[j]))
        comps+=len(exprs)**2
    for label in PROTOCOL['transfer']:
        for arm in PROTOCOL['arms']:
            z=rr(label+'_'+arm);verify(z);verify_decisions(z)
    d=rr('relabeling')
    for x in d['trials']:
        rows=x['typed_rows'];ren=x['renamed'];mapping=dict(x['mapping']);inv={v:k for k,v in mapping.items()};kind=x['context']['kind']
        assert ren==[[mapping[r[0]],*r[1:]] for r in rows]
        b,u=expected(kind,rows,True);b2,u2=expected(kind,ren,True)
        assert b==x['preferred']==sorted(inv[x] for x in b2)==x['mapped']
        assert u==x['missing'] and u2==x['renamed_missing']
    out=dict(checked_certificates=certs,checked_deferred=deferred,checked_decisions=checked_decisions,
        decisions_by_arm=dict(counts),independent_replay_proxy=verified_proxy,strict_labels=len(labels),new_ties=len(ties),
        checked_components=effects,composed_candidates=comps,checked_relabel_trials=len(d['trials']),
        prefix_replayed_runs=replay_runs,prefix_replay_proxy=replay_paid,prefix_replay_external_proxy=replay_ext,
        wall_seconds=time.monotonic()-start)
    (ROOT/'replay_summary.json').write_text(json.dumps(out,indent=1,sort_keys=True)+'\n');print(json.dumps(out,indent=1,sort_keys=True))
if __name__=='__main__':main('--prefix-replay' in sys.argv)

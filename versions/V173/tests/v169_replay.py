"""Post-run independent literal schedule/cost/policy and proof audit.
Exact replay of all survey/fork runs is optional (--prefix-replay)."""
import json,sys,time
from collections import Counter
from psolve import trajectory_preferences as A, preference_learning as L,scoped_preferences as S,outcome_learning as O,bound_composition as B,costed_bounds as C
from v169_experiment import ROOT,PROTOCOL,names,data,check,survey,read
def rr(k):return read(ROOT/(k+'.json'))
def main(prefix=False):
    start=time.monotonic();ns=names();prior=ns['V163'];scoped=ns['V166'];n=ns['candidate'];u=ns['uniform']
    assert rr('candidate_policy')==n and rr('uniform_policy')==u
    summary=rr('summary');ct=Counter();proof=rp=ext=reruns=0
    def rootkey(keys,r):return tuple(L.literal(e,r) for e in keys)
    def pickprior(rows):return min(rows,key=lambda r:L.key_for(L.read_name(prior)[2],r))[0]
    def best_model(nn,x):
        g,l,r=A.read_name(nn)
        return (l,'left') if g is None or L.literal(g[0],x)<=g[1] else (r,'right')
    def dispatch(nn,rows,x):
        key,br=best_model(nn,x);m=min(L.literal(key,r) for r in rows)
        b=sorted(r[0] for r in rows if L.literal(key,r)==m)
        return b,pickprior([r for r in rows if r[0] in b]),br
    def scoped_best(kind,rows):
        ks,st=S.read_name(scoped)[kind];p={q for pair,ss in st if len(ss)>=S.MIN_STATES for q in (pair,pair[::-1])}
        typed=[(*r,S.role(kind,r[0])) for r in rows]
        return sorted(y[0] for y in typed if not any((x[4],y[4]) in p and rootkey(ks,x)<rootkey(ks,y) for x in typed))
    def verify(z):
        nonlocal proof
        v,_=check('root',data(z['case']),z['certificate'])
        assert v==z['verified'] and v['certificate'] and 0<=z['paid']<=z['cap']
        ct['certificates']+=1;proof+=C.metrics({},v['replay']);assert C.metrics({},v['replay'])==z['external_replay_proxy']
        for q in z['stats']['decisions']:
            rows=q['rows'];kind=q['context']['kind'];ct['decisions']+=1
            if q.get('forced'):assert q['chosen'] in {r[0] for r in rows};continue
            if z['arm'] in ('candidate','uniform') and kind=='joint_evidence':
                x=[q['context'][k] for k in ('size','lower','checked_upper','provisional_upper')]+[q['paid'],q['remaining'],z['cap'],len(rows)]
                assert q['state']==x;nn=n if z['arm']=='candidate' else u
                b,i,br=dispatch(nn,rows,x)
                assert q['preferred']==b and q['chosen']==i and q['branch']==br and q['policy']==nn['name']
                assert bool(q['guard_task'])==(A.read_name(nn)[0] is not None)
            elif z['arm'] in ('candidate','uniform','V166','extra_target','extra_band'):
                b=scoped_best(kind,rows);assert b==q['preferred']
            else:assert q['chosen']==pickprior(rows);continue
            assert bool(q['fallback_task'])==(len(b)>1)
            assert q['chosen']==pickprior([r for r in rows if r[0] in b])
    def replay(z,forced=None):
        nonlocal reruns,rp,ext
        if not prefix:return
        a=survey(z['case'],prior,forced)
        for k in ('verified','paid','nodes','case_binding','certificate','checkpoints','intervened','omitted'):
            assert B.canonical(z[k])==B.canonical(a[k]),k
        assert z['stats']['decisions']==a['stats']['decisions']
        reruns+=1;rp+=a['paid'];ext+=a['external_replay_proxy']
    def cost(z,f):
        return [z['verified']['upper']-z['verified']['lower'],z['paid']-f['prefix_paid']]
    def enough(rs,cross):
        strict=[r for r in rs if r['direct'] and r['strict']]
        return len(strict)>=4 and len({r['case'] for r in strict}&set(cross))>=2
    def validate(mode):
        a=rr(mode+'_acquisition');runs=[];cross=[];all_plans=[];labels=[];ties=[];rs=[];frames_by={}
        cases=PROTOCOL['acquisition'];groups=a['groups'];assert [g['case'] for g in groups]==cases
        for g in groups:
            b=rr(g['base']);verify(b);replay(b);runs.append(b);case=g['case']
            qs=g['inspections'];fs=b['checkpoints'];frames_by[case]={f['index']:f for f in fs}
            eligible_count=sum(q['context']['kind']=='joint_evidence' and len(q['rows'])>1 for q in b['stats']['decisions'])
            assert len(fs)==min(eligible_count,PROTOCOL['max_menus']) and b['omitted']==max(0,eligible_count-PROTOCOL['max_menus'])
            assert len(qs)==len(fs)
            branches=set();plan={}
            eventids={e['id'] for e in g['meta_events']}
            for q,f in zip(qs,fs):
                ct['menus']+=1
                rows=f['rows'];x=[f['context'][k] for k in ('size','lower','checked_upper','provisional_upper')]+[f['prefix_paid'],f['remaining'],b['cap'],len(rows)]
                assert x==f['state'] and q['index']==f['index'] and q['band']==f['band']==min(3,4*(b['cap']-f['remaining'])//b['cap'])
                assert b['stats']['decisions'][f['index']]['rows']==rows
                c,ci,cb=dispatch(n,rows,x);v,vi,vb=dispatch(u,rows,x)
                for m,s,i,br in [('candidate',c,ci,cb),('uniform',v,vi,vb)]:
                    r=q[m];assert (r['best'],r['chosen'],r['branch'])==(s,i,br)
                    assert r['term_task'] in eventids and (r['guard_task'] is None or r['guard_task'] in eventids)
                    assert bool(r['fallback_task'])==(len(s)>1)
                    assert r['fallback_task'] is None or r['fallback_task'] in eventids
                branches.add(cb);relevant=c!=v and ci!=vi;assert relevant==q['disagreement']
                ct['disagreements']+=relevant
                if f['band'] not in plan and (relevant or mode=='band'):
                    pair=[ci,vi] if relevant else [vi,min(r[0] for r in rows if r[0]!=vi)]
                    plan[f['band']]=dict(index=f['index'],band=f['band'],pair=pair,forks=sorted(set(pair)-{f['chosen']}),direct=relevant)
            assert sorted(branches)==g['branches']
            if branches=={'left','right'}:cross.append(case)
            expected=[plan[k] for k in sorted(plan)]
            assert len(expected)==len(g['plans'])
            for p,z in zip(expected,g['plans']):
                assert all(z[k]==v for k,v in p.items()) and z['task'] in eventids
            all_plans.append(g['plans'])
        assert cross==a['observed_crossing'];slots=len(cases);cost_cap=PROTOCOL['work_cap']
        queue=[(case,plans[j]) for j in range(4) for case,plans in zip(cases,all_plans) if j<len(plans)]
        stop='plans_exhausted'
        pos=0
        for case,p in queue:
            if enough(rs,cross):assert p['status']=='stopped';stop='sufficient_strict_direct_evidence';continue
            if slots+len(p['forks'])>PROTOCOL['slots']:assert p['status']=='unfunded';stop='budget_exhausted';continue
            assert p['status']=='bought';r=a['records'][pos];pos+=1;slots+=len(p['forks']);f=frames_by[case][p['index']]
            assert r['case']==case and r['pair']==p['pair'] and r['index']==p['index'] and r['band']==p['band'] and r['direct']==p['direct']
            base=runs[cases.index(case)];byid={f['chosen']:base};alt=[]
            for i,path in zip(p['forks'],r['paths']):
                z=rr(path);verify(z);replay(z,dict(f,forced=i));runs.append(z);alt.append(z)
                assert z['intervened']['chosen']==i and z['intervened']['signature']==f['signature'];byid[i]=z
            assert len(alt)==len(p['forks'])==len(r['paths'])
            outcomes=[cost(byid[i],f) for i in p['pair']];assert outcomes==r['outcomes']
            assert r['strict']==(outcomes[0]!=outcomes[1])
            winner=('candidate' if outcomes[0]<outcomes[1] else 'uniform' if outcomes[1]<outcomes[0] else 'tie') if p['direct'] else 'not_direct'
            assert r['winner']==winner
            ls,ts=O.labels(f,base,alt);ls=A.attach(ls,f,case,cost_cap);assert ls==r['all_labels'] and ts==r['all_ties']
            wanted=set(p['pair']);l=[d for d in ls if {d['winner'][0],d['loser'][0]}==wanted];t=[d for d in ts if set(d['actions'])==wanted]
            assert l==r['labels'] and t==r['ties'] and len(l)+len(t)==1
            labels+=l;ties+=t;rs.append(r);ct['queries']+=1
        if enough(rs,cross):stop='sufficient_strict_direct_evidence'
        assert pos==len(a['records']) and rs==a['records'] and labels==a['labels'] and ties==a['ties'] and stop==a['stop']
        assert slots==a['slots']==len(runs) and slots*cost_cap==a['allocated']<=a['limit']==PROTOCOL['slots']*cost_cap
        assert a['cost']['entire_restart_proxy']==sum(z['paid'] for z in runs)<=a['allocated']
        assert a['cost']['external_replay_proxy']==sum(z['external_replay_proxy'] for z in runs)
        assert a['cost']['duplicated_prefix_proxy']==sum(z['intervened']['prefix_paid'] for z in runs if z['intervened'] is not None)
        assert a['direct_comparisons']==sum(r['direct'] for r in rs)
        assert a['direct_strict']==sum(r['direct'] and r['strict'] for r in rs)
        assert a['direct_winners']==dict(Counter(r['winner'] for r in rs if r['direct']))
        assert a['validation_gate']==A.validation_gate(n,u,labels)
        assert a['observed_menus']==sum(len(g['inspections']) for g in groups)
        assert a['disagreement_menus']==sum(q['disagreement'] for g in groups for q in g['inspections'])
        return a
    aa=validate('target');bb=validate('band')
    extra=Counter()
    for case in PROTOCOL['transfer']:
        for arm in PROTOCOL['arms']:
            z=rr(case+'_'+arm);verify(z)
            s=summary['transfer'][case][arm];assert z['verified']==s['verified'] and z['paid']==s['paid'] and z['cap']==s['cap']
            if arm.startswith('extra_'):extra[arm]+=z['cap']-PROTOCOL['work_cap']
    assert extra=={'extra_target':aa['allocated'],'extra_band':bb['allocated']}
    out=dict(checked=dict(ct),target_stop=aa['stop'],band_stop=bb['stop'],prefix_replayed_runs=reruns,prefix_replay_paid=rp,
        prefix_replay_external_proxy=ext,independent_proof_proxy=proof,extra_allocated=dict(extra),wall_seconds=time.monotonic()-start)
    (ROOT/'replay_summary.json').write_text(json.dumps(out,indent=1,sort_keys=True)+'\n');print(json.dumps(out,indent=1,sort_keys=True))
if __name__=='__main__':main('--prefix-replay' in sys.argv)

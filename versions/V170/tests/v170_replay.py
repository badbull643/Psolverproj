"""Independent post-run literal certificate/dispatch and exact-prefix audit.
Proof of operational induction supplied in V170_PROTOCOL.md. Reconstruct
concrete frontier by full deterministic prefix replay, not trust JSON masks.
"""
import json,sys,time
from collections import Counter
from psolve import trajectory_preferences as A,preference_learning as L,scoped_preferences as S,bound_composition as B,costed_bounds as C,evidence_allocation as E
from v170_experiment import ROOT,PROTOCOL,names,data,check,probe,reference
def rr(k):return json.loads((ROOT/(k+'.json')).read_text())
def main(exact=False):
    start=time.monotonic();ns=names();n,u,prior,scoped=(ns[k] for k in ('candidate','uniform','V163','V166'))
    assert rr('candidate_policy')==n and rr('uniform_policy')==u
    s=rr('summary');ct=Counter();proof=rp=ext=0
    def rk(keys,r):return tuple(L.literal(e,r) for e in keys)
    def prior_pick(rows):return min(rows,key=lambda r:L.key_for(L.read_name(prior)[2],r))[0]
    def semantic(nn,rows,x):
        g,l,r=A.read_name(nn);left=g is None or L.literal(g[0],x)<=g[1];key=l if left else r
        value=min(L.literal(key,r) for r in rows)
        best=sorted(r[0] for r in rows if L.literal(key,r)==value)
        return best,prior_pick([r for r in rows if r[0] in best]),'left' if left else 'right'
    def scoped_best(kind,rows):
        ks,st=S.read_name(scoped)[kind];p={q for pair,ss in st if len(ss)>=S.MIN_STATES for q in (pair,pair[::-1])}
        typed=[(*r,S.role(kind,r[0])) for r in rows]
        return sorted(y[0] for y in typed if not any((x[4],y[4]) in p and rk(ks,x)<rk(ks,y) for x in typed))
    def checkcert(z,arm):
        nonlocal proof
        if z['certificate'] is not None:
            v,_=check('root',data(z['case']),z['certificate'])
            assert z['verified']==v and v['certificate'];ct['certificates']+=1
            proof+=C.metrics({},v['replay']);assert C.metrics({},v['replay'])==z['external_replay_proxy']
        else:assert z['verified'] is None and z['external_replay_proxy']==0
        assert 0<=z['paid']<=z['cap']
        for q in z['stats']['decisions']:
            rows=q['rows'];kind=q['context']['kind'];ct['decisions']+=1
            if arm=='uniform' and kind=='joint_evidence':
                x=[q['context'][k] for k in ('size','lower','checked_upper','provisional_upper')]+[q['paid'],q['remaining'],z['cap'],len(rows)]
                assert q['state']==x
                b,i,br=semantic(u,rows,x);assert q['preferred']==b and q['chosen']==i and q['branch']==br and q['policy']==u['name']
                assert bool(q['fallback_task'])==(len(b)>1)
            elif arm in ('uniform','V166','extra_budget_V166'):
                b=scoped_best(kind,rows);assert b==q['preferred'] and q['chosen']==prior_pick([r for r in rows if r[0] in b])
            else:assert q['chosen']==prior_pick(rows)
    def inspect(f,q,events):
        rows=f['rows'];x=f['state'];c,ci,cb=semantic(n,rows,x);v,vi,vb=semantic(u,rows,x)
        assert q['index']==f['index'] and q['band']==f['band'] and q['disagreement']==(c!=v and ci!=vi)
        for key,b,i,br in [('candidate',c,ci,cb),('uniform',v,vi,vb)]:
            r=q[key];assert (r['best'],r['chosen'],r['branch'])==(b,i,br)
            assert r['term_task'] in events and (r['guard_task'] is None or r['guard_task'] in events)
            assert bool(r['fallback_task'])==(len(b)>1) and (r['fallback_task'] is None or r['fallback_task'] in events)
        ct['menu_inspections']+=1;ct['disagreements']+=q['disagreement']
    def pack(m,es):
        # Independent direct list-based disjoint-set reconstruction rather
        # than reachability.mask_ceiling or projection._upper.
        selected=[]
        for e in es:
            if e&m==e and all(not (e&v) for v in selected):selected.append(e)
        return selected
    def check_envelope(f,edges):
        z=f['envelope'];x=f['state'];n=x[0]
        if z['kind']=='trivial_n':
            assert z==dict(kind='trivial_n',ceiling=n)
        else:
            assert z['kind']=='frontier_descendant_v1' and f['context']['checked_upper']==n and x[3]<n
            assert z['masks']==sorted(set(m for m,u in f['heap'])) and len(z['masks'])==len(z['entries'])
            w=E.witness_certificate(n,edges,z['best']);assert w['lower']==f['snapshot']['relaxation_lower'] and f['snapshot']['upper']==x[3]
            assert f['snapshot']['open_nodes']==len(f['heap'])
            assert x[3]==max([w['lower']]+[u for m,u in f['heap']])
            for m,u0 in f['heap']:assert u0==m.bit_count()-len(pack(m,edges))
            cs=[]
            for m,row in zip(z['masks'],z['entries']):
                active=[e for e in edges if e&m==e];chosen=pack(m,edges);p=len(chosen)
                if all(e.bit_count()==2 for e in active):k=1;rule='pair_deletion';cnt=0
                else:k=max([1]+[sum(1 for v in chosen if e&v) for e in active]);rule='maximal_pack';cnt=len(active)*p
                upper=m.bit_count()-((p+k-1)//k)
                assert row==dict(mask=m,pack=chosen,k=k,rule=rule,ceiling=upper,active_edges=len(active),intersection_tests=cnt)
                ct['frontier_masks']+=1;ct['pack_intersection_tests']+=cnt;ct['rule_'+rule]+=1;cs.append(upper)
            assert z['current']==x[3] and z['ceiling']==max([x[3],w['lower']]+cs)
        assert x[1]<=z['ceiling']<=n
        a=f['abstract'];assert a['lower']==x[1] and a['ceiling']==z['ceiling'] and a['required_gap']==10
        assert a['possible']==(z['ceiling']-x[1]>=10)
        ct['envelopes']+=1
    def replay(z,func,keys):
        nonlocal rp,ext
        if not exact:return
        q=func(z['case'],ns)
        for k in keys:assert B.canonical(q[k])==B.canonical(z[k]),k
        ct['exact_replays']+=1;rp+=q['paid'];ext+=q['external_replay_proxy']
    cases=PROTOCOL['exposed']+PROTOCOL['fresh'];known=Counter()
    for case in cases:
        p,r=rr(case+'_probe'),rr(case+'_reference');edges=data(case)[1]
        checkcert(p,'prior');checkcert(r,'prior')
        assert p['charged']==p['paid']+p['reserved']<=PROTOCOL['probe_cap']
        assert len(p['frames'])<=PROTOCOL['max_menus'] and not r['omitted']
        assert len(r['checkpoints'])==sum(q['context']['kind']=='joint_evidence' and len(q['rows'])>1 for q in r['stats']['decisions'])
        events={e['id'] for e in p['meta_events']};revents={e['id'] for e in r['meta_events']}
        fidx={f['index']:f for f in r['checkpoints']}
        for f in p['frames']:
            assert f['abstract']['task'] in events
            inspect(f,f['inspection'],events);check_envelope(f,edges)
            x=[f['context'][k] for k in ('size','lower','checked_upper','provisional_upper')]+[f['prefix_paid'],f['remaining'],p['cap'],len(f['rows'])]
            assert f['state']==x and f['reserved']+f['prefix_paid']+f['remaining']==p['cap']
            if len(f['rows'])>1:assert fidx[f['index']]['signature']==f['signature']
            if 'dispatched' in f:
                assert f['dispatched']==prior_pick(f['rows'])<0
                assert f['prefix_paid']+f['reserved']+next(row[2] for row in f['rows'] if row[0]==f['dispatched'])<=PROTOCOL['probe_cap']
        for f,q in zip(r['checkpoints'],r['inspections']):inspect(f,q,revents)
        hits=[q['index'] for q in r['inspections'] if q['disagreement']]
        if p['status']=='witnessed':
            f=p['frames'][-1];assert f['inspection']['disagreement'] and f['abstract']['possible'] and f['index'] in hits
        elif p['status']=='excluded':
            f=p['frames'][-1];assert not f['abstract']['possible'] and not any(i>=f['index'] for i in hits)
        elif p['status']=='completed_no_disagreement':assert p['certificate']==r['certificate'] and not hits
        else:
            assert p['status']=='unresolved' and p['reason'] in ('menu_cap','cover_boundary','encumbered_cap')
            f=p['frames'][-1];assert not f['inspection']['disagreement'] and f['abstract']['possible']
            if p['reason']=='menu_cap':assert len(p['frames'])==PROTOCOL['max_menus']
            elif p['reason']=='cover_boundary':assert f['planned']==prior_pick(f['rows'])>=0
            else:assert f['prefix_paid']+f['reserved']+next(row[2] for row in f['rows'] if row[0]==f['planned'])>PROTOCOL['probe_cap']
        known[p['status']]+=1
        assert s['results'][case]['reference_hits']==hits and s['results'][case]['status']==p['status']
        replay(p,probe,('status','reason','frames','paid','reserved','charged','certificate','verified','stats','nodes'))
        replay(r,reference,('checkpoints','inspections','paid','certificate','verified','stats','nodes','omitted'))
    extra=0
    for case in PROTOCOL['transfer']:
        for arm in ('uniform','V166','extra_budget_V166'):
            z=rr(case+'_'+arm);checkcert(z,arm);assert s['transfer'][case][arm]['verified']==z['verified']
            if arm=='extra_budget_V166':extra+=z['cap']-PROTOCOL['horizon']
    assert extra==s['extra_allocated']==len(PROTOCOL['fresh'])*PROTOCOL['probe_cap']
    out=dict(checked=dict(ct),statuses=dict(known),reexecution_paid=rp,reexecution_external=ext,
        independent_proof_proxy=proof,extra_allocated=extra,wall_seconds=time.monotonic()-start)
    (ROOT/'replay_summary.json').write_text(json.dumps(out,indent=1,sort_keys=True)+'\n');print(json.dumps(out,indent=1,sort_keys=True))
if __name__=='__main__':main('--prefix-replay' in sys.argv)

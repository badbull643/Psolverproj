"""Independent saved-certificate and incremental decision audit."""
import json
from collections import Counter
from copy import deepcopy
from v173_experiment import *
from psolve import evidence_allocation as E
def load(k):return json.loads((ROOT/(k+'.json')).read_text())
def audit(z):
    f,n,r,cap,arm=(z[k] for k in ('family','n','rep','cap','arm'));_,es=data(f,n,r)
    assert list(es)==z['edges'] and D.binding(n,es)==z['binding']
    cert=z['certificate'];assert I.verify_any(n,es,cert)==z['verified'] and 0<=z['paid']<=cap
    tr=z['incremental'];u=z['stats']['usage'];counts=Counter()
    if tr is None:return counts
    assert tr['planning']==sum(tr['planning_counts'].values())==u.get('incremental_planning',0)
    assert tr['planning']<=min(X.PLAN_CAP,cap//2)
    paid=C.metrics(u,z['stats']['verification'])+u.get('root_greedy_offers',0)+u.get('root_witness_checks',0)+tr['planning']+u.get('incremental_check',0)+u.get('incremental_scheduler',0)
    assert paid==z['paid'];counts[tr['reason']]+=1
    if 'initial_bounds' not in tr:
        assert cert['kind']=='finite_evidence_v1';return counts
    pa=tr['patterns'];bo=deepcopy(tr['initial_bounds']);branches=tr['planned_branches'];keys=sorted(pa)
    sep=tr['separator'];blocks=tr['blocks'];sm=X.mask(sep)
    conditional=cert['conditional'] if cert['kind']=='conditional_intersection_v1' else cert
    assert conditional['kind']=='conditional_interval_v1'
    cv=I.verify(n,es,conditional);assert [cv['lower'],cv['upper']]==tr['conditional_interval']
    assert tr['check_proxy']==I.structural_charge(n,es,sep,blocks)==u.get('incremental_check',0)
    used=set()
    for j,row in enumerate(branches):
        chosen=X.mask(v for i,v in enumerate(sep) if j>>i&1);assert row['chosen']==chosen
        if 'conflict' in row:
            assert row['conflict'] in es and row['conflict']&chosen==row['conflict'];continue
        residual=tuple(e&~sm for e in es if not e&(sm^chosen))
        for (order,key),vs in zip(row['parts'],blocks):
            assert sorted(order)==vs
            k=len(order);ce=B.induced(tuple(order),residual)
            assert pa[key]==dict(size=k,edges=list(ce)) and key==D.identity(k,ce)
            used.add(key)
    assert used==set(pa)==set(bo)
    for key,p in pa.items():
        k=p['size'];ce=p['edges'];b=bo[key];used_mask=0
        assert b['lower']==b['witness'].bit_count() and 0<=b['witness']<1<<k and all(e&b['witness']!=e for e in ce)
        for edge in b['pack']:
            assert edge in ce and not edge&used_mask;used_mask|=edge
        assert b['upper']==k-len(b['pack']) and b['lower']<=b['upper']
    lo,hi,rows=I.intervals(branches,bo);assert [lo,hi]==tr['initial_interval']
    spending=tr['planning'];entries=0;seen=set();round_work=tr['round_proxy']
    vd=D.Verifier()
    for step in tr['steps']:
        spending+=round_work
        assert [lo,hi]==step['prior'] and [list(t) for t in rows]==step['rows']
        assert step['active']==[j for j,l,up in rows if up>lo]
        gain,ups=I.offers(branches,bo,rows,lo,full=tr['full'])
        menu=[]
        for i,key in enumerate(keys):
            if not gain[key]:continue
            k=pa[key]['size'];ent=1<<k;cost=2*ent+k*k
            if spending+cost<=tr['acquisition_ceiling'] and entries+ent<=budget(cap).table_entries and len(seen)+32<D.MAX_PROOFS:
                menu.append((i,gain[key],cost,-ups[key]))
        assert [list(t) for t in menu]==step['menu']
        assert step['choice']==min(map(C.literal_score,menu))[-1]
        key=step['key'];assert key==keys[step['choice']] and key not in seen
        ref=step['ref'];node=conditional['tables'][ref];p=pa[key]
        assert node['size']==p['size'] and node['edges']==p['edges']
        value=vd.check(ref,conditional['tables']);w=step['witness']
        assert value==step['exact']==w.bit_count() and all(e&w!=e for e in p['edges'])
        assert bo[key]['lower']<=value<=bo[key]['upper']
        bo[key].update(lower=value,upper=value,witness=w)
        a,b,rr=I.intervals(branches,bo);assert [a,b]==step['after'] and lo<=a<=b<=hi
        assert 2*(1<<p['size'])<=step['charged']<=2*(1<<p['size'])+p['size']**2
        spending+=step['charged'];entries+=1<<p['size'];seen.add(key);lo,hi,rows=a,b,rr
        counts['acquisitions']+=1
    assert tr['conditional_interval']==[lo,hi] and tr['acquired']==len(seen)==len(conditional['tables'])
    assert tr['dominated']==[j for j,l,up in rows if up<=lo]
    assert set(tr['refs'])==seen and set(tr['refs'].values())==set(conditional['tables'])
    assert tr['skipped_uncertain']==tr['uncertain_patterns']-tr['acquired']
    assert u.get('incremental_scheduler',0) in (len(seen)*round_work,(len(seen)+1)*round_work)
    assert tr['conditional_paid']==tr['planning']+sum(s['charged'] for s in tr['steps'])+u.get('incremental_scheduler',0)+tr['check_proxy']
    counts['assignment_branches']+=len(branches);counts['skipped_uncertain']+=tr['skipped_uncertain']
    if cert['kind']=='conditional_intersection_v1':
        fv=E.verify(n,es,cert['fallback']);assert tr['fallback_interval']==[fv['lower'],fv['upper']]
        assert tr['combined_interval']==[z['verified']['lower'],z['verified']['upper']]
        if z['verified']['upper']<fv['upper'] or z['verified']['lower']>fv['lower']:counts['partial_improves_fallback']+=1
        if z['verified']['upper']<hi or z['verified']['lower']>lo:counts['fallback_improves_partial']+=1
    return counts
def main():
    counts=Counter();runs=reruns=0
    for f,n,r,cap in cases():
        for arm in arms(f,n,r,cap):
            z=load(label(f,n,r,cap,arm));counts.update(audit(z));runs+=1
            if r==0 and cap==192000 and arm in PROTOCOL['arms']:
                q=run(f,n,r,cap,arm)
                for k in ['certificate','paid','verified','incremental','conditional','component','obligations','old_meta']:
                    assert json.loads(json.dumps(q[k]))==z[k],(k,f,n,arm)
                reruns+=1
    out=dict(certificates=runs,trajectory_reruns=reruns,audit=dict(counts));save('replay_summary',out);print(out,flush=True)
if __name__=='__main__':main()

"""Replay all independently checked certificates; fixed 30 exact reruns."""
import json
from collections import Counter
from v172_experiment import *
from psolve import terms as T
def load(k):return json.loads((ROOT/(k+'.json')).read_text())
def audit(z):
    f,n,r,cap,arm=(z[k] for k in ('family','n','rep','cap','arm'))
    _,es=data(f,n,r)
    assert list(es)==z['edges'] and D.binding(n,es)==z['binding']
    assert X.verify_any(n,es,z['certificate'])==z['verified'] and 0<=z['paid']<=cap
    tr=z['conditional'];u=z['stats']['usage'];counts=Counter()
    if tr is not None:
        assert tr['planning']==sum(tr['planning_counts'].values())==u.get('conditional_planning',0)
        assert tr['planning']<=min(X.PLAN_CAP,cap//2)
        # Inherited cost metric includes internal replay; add explicit new charges.
        paid=C.metrics(u,z['stats']['verification'])+u.get('root_greedy_offers',0)+u.get('root_witness_checks',0)+tr['planning']+u.get('conditional_check',0)
        assert paid==z['paid']
        if tr['status']=='closed':
            cert=z['certificate'];assert z['verified']['exact'] and cert['kind']=='conditional_exact_v1'
            assert tr['actual_work']==z['paid']<=tr['work_bound']
            assert tr['check_proxy']==X.verify_charge(n,es,tr['separator'],tr['blocks'])==u.get('conditional_check',0)
            assert tr['unique_patterns']==len(cert['tables']) and tr['entries']==sum(len(x['table']) for x in cert['tables'].values())==u['table_entries']
            assert tr['pattern_occurrences']==sum(len(x.get('parts',[])) for x in cert['branches'])
            assert tr['pattern_occurrences']-tr['unique_patterns']==u['conditional_name_reuses']
            assert tr['raw_patterns']>=tr['unique_patterns']
            assert tr['best_assignment'] in {b['chosen'] for b in cert['branches'] if b.get('upper')==z['verified']['upper']}
            counts['conditional_closed']+=1;counts['assignment_branches']+=len(cert['branches'])
            counts['transported_occurrences']+=tr['pattern_occurrences']
            counts['unique_checked_tables']+=tr['unique_patterns']
        else:
            assert z['certificate']['kind']=='finite_evidence_v1'
            counts[tr['reason']]+=1
    return counts
def main():
    counts=Counter();runs=reruns=0
    for f,n,r,cap in cases():
        for arm in arms(f,n,r,cap):
            z=load(label(f,n,r,cap,arm));counts.update(audit(z));runs+=1
            if r==0 and cap==192000 and arm in PROTOCOL['arms']:
                q=run(f,n,r,cap,arm)
                for k in ['certificate','paid','verified','conditional','component','obligations','old_meta']:
                    assert json.loads(json.dumps(q[k]))==z[k],(k,f,n,arm)
                reruns+=1
    out=dict(certificates=runs,trajectory_reruns=reruns,audit=dict(counts));save('replay_summary',out);print(out,flush=True)
if __name__=='__main__':main()

"""Exact prior prefix, purchase/calibration, held-out and proof replay."""
import sys
from acquisition_experiment import *
def same(a,b):return A.canonical(a)==A.canonical(b)
def strip(z):return {k:v for k,v in z.items() if k not in ('search_cpu_ns','search_wall_ns','solve_cpu_ns')}
def replay_prior(z,f,lib):
    g,old,paths=get_prior(z['group']['id'],f)
    assert g==z['group'] and paths==z['source_paths']
    cs=[ctx(r,f) for r in g['rows']]
    assert list(N.features(cs))==z['feature'] and setup_rows(cs)==z['setup_rows']
    for a,steps in z['traces'].items():
        if a in old:
            assert steps==[s for s in old[a] if s['spent']<=f['pilot_trial_cap']]
            continue
        checked={};lane=M.Lane(cs,registry(a,lib),f,checked)
        for s in steps:
            v=lane.step(s['consumed'])
            if s['reason']=='wall_cutoff':v['reason']='wall_cutoff';v['available']=s['available']
            assert v==s,(g['id'],a,s['spent'])
        assert checked==z['evidence'][a]
        print('exact new pilot replay',g['id'],a,lane.a.trials,flush=True)
def main():
    f=frozen();lib=library();ps=[read(ROOT/(tag+'_prior.json')) for tag in f['prior_groups']]
    model=read(ROOT/'model.json');assert same(model,calibrate(f,ps))
    for r in model['records']:
        for o in r['outcomes']:assert all(M.verify_decision(d) for d in o['decisions'])
    for c in model['calibration']['candidates']:
        for i,d in enumerate(c['decisions']):assert N.verify_purchase(d,model['profiles'][:i]+model['profiles'][i+1:],f['portfolios'])
    choices=sys.argv[1:] or f['prior_groups']+[g['id'] for g in f['heldout_groups']]
    for z in ps:
        if z['group']['id'] in choices:replay_prior(z,f,lib)
    for g in f['heldout_groups']:
        if g['id'] not in choices:continue
        for mode in f['modes']:
            old=read(ROOT/(g['id']+'_'+mode+'.json'))
            if old['purchase'] is not None:assert N.verify_purchase(old['purchase'],model['profiles'],f['portfolios'])
            assert all(M.verify_decision(d) for d in old['decisions'])
            new=run(g,mode,f,lib,model,replay=old)
            assert same(strip(new),strip(old)),(g['id'],mode)
            print('exact heldout replay',g['id'],mode,old['spent'],flush=True)
if __name__=='__main__':main()

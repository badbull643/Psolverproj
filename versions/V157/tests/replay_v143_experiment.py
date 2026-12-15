"""Rebuild exact allocations, counterfactual pilot calibration and checked
held-out searches. Replay recorded trial counts rather than wall times."""
import sys
from symbolic_control_experiment import *
def strip(z):
    return {k:v for k,v in z.items() if k not in ('search_cpu_ns','search_wall_ns','solve_cpu_ns')}
def replay_pilot(z,f,lib):
    cs=[ctx(row,f) for row in z['group']['rows']]
    for arm in f['control_arms']:
        checked={};lane=M.Lane(cs,registry(arm,lib),f,checked)
        for s in z['traces'][arm]:
            new=lane.step(s['consumed'])
            if s['reason']=='wall_cutoff':
                new['reason']='wall_cutoff';new['available']=s['available']
            assert new==s,(z['group']['id'],arm,s['spent'])
        assert checked==z['evidence'][arm]
        print('exact pilot replay',z['group']['id'],arm,lane.a.trials,flush=True)
def main():
    f=frozen();lib=library(f);assert lib==read(ROOT/'hierarchy.json')
    ps=[read(ROOT/(g['id']+'.json')) for g in f['pilot_groups']]
    z=calibrate(f,ps);assert z==read(ROOT/'calibration.json')
    for p in z['candidates']:
        for r in p['runs']:
            assert all(M.verify_decision(d) for d in r['decisions'])
    choices=sys.argv[1:] or [g['id'] for g in f['pilot_groups']+f['heldout_groups']]
    for g in ps:
        if g['group']['id'] in choices:replay_pilot(g,f,lib)
    for g in f['heldout_groups']:
        if g['id'] not in choices:continue
        for mode in f['modes']:
            old=read(ROOT/(g['id']+'_'+mode+'.json'))
            assert all(M.verify_decision(d) for d in old['decisions'])
            new=run(g,mode,f,lib,z['policy'],replay=old)
            assert strip(old)==strip(new),(g['id'],mode)
            print('exact held-out replay',g['id'],mode,old['spent'],flush=True)
if __name__=='__main__':main()

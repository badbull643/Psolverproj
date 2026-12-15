from acquisition_experiment import *
def summary(groups,f):
    out={}
    for g in groups:
        rs={m:read(ROOT/(g['id']+'_'+m+'.json')) for m in f['modes']}
        target=min(M.score(z['best']) for z in rs.values() if z['best'] is not None)
        r={}
        for mode,z in rs.items():
            ar={}
            for s in z['steps']:ar[s['arm']]=s['state']['spent']
            assert z['spent']==sum(ar.values())<=f['trial_cap']
            first=next((s['total'] for s in z['steps'] if M.score(s['state']['best'])==target),None)
            r[mode]=dict(score=M.score(z['best']),trials=z['spent'],first_common_best_checkpoint=first,arms=z['arms'],opened=z['opened'],
                actual_arm_trials=ar,setup_rows=z['setup_rows'],stop=z['stop'],matches_best=M.score(z['best'])==target,
                decisions=len(z['decisions']),checks=sum('certificate' in c for p in z['checked'].values() for c in p['checks']),
                rejections=sum('rejection' in c for p in z['checked'].values() for c in p['checks']),
                search_cpu_ns=z['search_cpu_ns'],search_wall_ns=z['search_wall_ns'],solve_cpu_ns=z['solve_cpu_ns'],
                literal=[R.decode(x['literal']) for x in z['results']],
                backend=[None if x['result'] is None else [x['result']['status'],x['result']['lower'],x['result']['upper']] for x in z['results']])
        out[g['id']]=r
    return out
def totals(rs,f):
    return {m:dict(trials=sum(r[m]['trials'] for r in rs.values()),opened=sum(len(r[m]['opened']) for r in rs.values()),
              setup_rows=sum(r[m]['setup_rows'] for r in rs.values()),best_matches=sum(r[m]['matches_best'] for r in rs.values()),
              checks=sum(r[m]['checks'] for r in rs.values()),rejections=sum(r[m]['rejections'] for r in rs.values()),
              search_cpu_ns=sum(r[m]['search_cpu_ns'] for r in rs.values())) for m in f['modes']}
def main():
    f=frozen();ps=[read(ROOT/(tag+'_prior.json')) for tag in f['prior_groups']]
    paid=dict(new_trials=sum(x['trials'] for z in ps for x in z['paid'].values()),
             new_cpu_ns=sum(x['cpu_ns'] for z in ps for x in z['paid'].values()),
             new_setup_rows=sum(x['literal_rows'] for z in ps for x in z['paid'].values()),
             new_context_checks=sum(x['context_checks'] for z in ps for x in z['paid'].values()),
             reused_prefix_trials=sum(z['traces'][a][-1]['spent'] for z in ps for a in z['source_paths']),
             initial_failed_trials=6144,initial_failed_cpu_ns=None,
             calibration_cpu_ns=read(ROOT/'calibration_timing.json')['cpu_ns'])
    core=summary(f['heldout_groups'],f)
    z=dict(paid=paid,model=read(ROOT/'model.json')['calibration']['mode'],fee=read(ROOT/'model.json')['calibration']['fee'],
           core=core,core_totals=totals(core,f))
    if '--hard' in sys.argv:
        from v144_hard_transfer import hard
        h=summary(hard(),f);z.update(hard=h,hard_totals=totals(h,f))
    save(ROOT/'summary.json',z)
    print('acquisition',paid,'model',z['model'],z['fee'])
    for panel in ('core','hard'):
        if panel not in z:continue
        for tag,rr in z[panel].items():
            print(tag,[(m,x['trials'],x['score'],x['setup_rows'],x['first_common_best_checkpoint']) for m,x in rr.items()])
        print(panel,'totals',z[panel+'_totals'])
if __name__=='__main__':main()

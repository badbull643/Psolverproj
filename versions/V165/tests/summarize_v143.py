from symbolic_control_experiment import *
def summarize():
    f=frozen();cal=read(ROOT/'calibration.json');out={}
    for group in f['heldout_groups']:
        rs={m:read(ROOT/(group['id']+'_'+m+'.json')) for m in f['modes']}
        target=min(M.score(z['best']) for z in rs.values() if z['best'] is not None)
        r={}
        for m,z in rs.items():
            arm={}
            for step in z['steps']:arm[step['arm']]=step['state']['spent']
            assert z['spent']==sum(arm.values())<=f['trial_cap']
            first=next((v['total'] for v in z['steps'] if M.score(v['state']['best'])==target),None)
            r[m]=dict(score=M.score(z['best']),spent=z['spent'],first_common_best_checkpoint=first,stop=z['stop'],
                arms=arm,decisions=len(z['decisions']),checked_programs=len(z['checked']),
                certificates=sum('certificate' in c for v in z['checked'].values() for c in v['checks']),
                rejections=sum('rejection' in c for v in z['checked'].values() for c in v['checks']),
                search_cpu_ns=z['search_cpu_ns'],search_wall_ns=z['search_wall_ns'],solve_cpu_ns=z['solve_cpu_ns'],
                literal=[R.decode(x['literal']) for x in z['results']],
                backend=[None if x['result'] is None else (x['result']['status'],x['result']['lower'],x['result']['upper']) for x in z['results']])
        out[group['id']]=r
    pilots=[read(ROOT/(g['id']+'.json')) for g in f['pilot_groups']]
    paid=dict(trials=sum(steps[-1]['spent'] for z in pilots for steps in z['traces'].values()),
              cpu_ns=sum(t['cpu_ns'] for z in pilots for t in z['timings'].values()),
              certificate_checks=sum(len(p['checks']) for z in pilots for ev in z['evidence'].values() for p in ev.values()))
    return dict(policy=cal['policy'],pilot_paid=paid,groups=out)
if __name__=='__main__':
    z=summarize();save(ROOT/'summary.json',z)
    print('policy',z['policy'],'paid pilot',z['pilot_paid'])
    for k,v in z['groups'].items():
        print(k)
        for m,w in v.items():print(m,w['score'],w['spent'],w['first_common_best_checkpoint'],w['stop'],w['arms'],w['certificates'],w['rejections'],w['literal'],w['backend'],round(w['search_cpu_ns']/1e9,2))

"""Post-primary-design engineering controls, not training/selection data.

Force a route to exercise verified reuse when the pilot has useful DAG
nodes but no complete joint proof. Explicitly not an empirical learned route.
"""
import json
from psolve import opportunity as U,decision as E,terms as T,strategy as Q
from opportunity_experiment import load,settings,ROOT
from test_planning import ctx

def partial_task(positive):
    a,b,c,x,y,z,h,i=map(T.var,('pc_a','pc_b','pc_c','pc_x','pc_y','pc_z','pc_h','pc_i'))
    root=T.named('partial_root',h<=i)
    if positive:
        ps=(a<=b,b<=c,x<=y,y<=z,root);ts=(root,a<=c,x<=z)
        q=E.Quota(trials=48,guard_trials=48,states=20,nodes=10,expansions=1)
    else:
        ps=(a<=b,b<=c,x==y,root);ts=(root,x==y+1,a<=c)
        q=E.Quota(trials=30,guard_trials=30,states=20,nodes=10,expansions=6)
    return Q.Task('forced_partial_'+str(positive),ctx(ps,ts),ts,positive),q

def run_control(g,prior,lim,positive):
    t,q=partial_task(positive);d=E.probe_descriptor(t,g,prior,lim);diag=U.run(d,q);U.verify(diag)
    s=diag['sites'][0];route=[dict(key=s['candidates'][0]['key'],min_gain=1,max_cost=q.trials)]
    rows={m:U.run(d,q,m,route if m!='skip' else ()) for m in ('skip','learned_adaptive','learned_reuse')}
    for r in rows.values():U.verify(r)
    assert U.view(rows['learned_reuse'])['imported']>0 and U.view(rows['learned_adaptive'])['imported']==0
    assert all((U.view(v)['report']['bundle'] is not None)==positive for v in rows.values())
    return dict(task=t.to_data(),diagnostic=diag,forced_route=route,runs=rows)
def main():
    f,g,p,_=load();_,lim,_=settings(f);rows=[run_control(g,p['prior'],lim,b) for b in (True,False)]
    (ROOT/'partial_controls.json').write_text(json.dumps(rows,separators=(',',':')))
    for row in rows:print(row['task']['name'],{m:{k:U.view(r)[k] for k in ('charged_probes','imported','fallbacks')} for m,r in row['runs'].items()})
if __name__=='__main__':main()

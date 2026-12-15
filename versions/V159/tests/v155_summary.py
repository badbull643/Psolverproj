"""Verify all frozen V155 decisions and exact workload parity."""
from v155_experiment import *
def eval_report(z):
    return z.get('evaluator',z.get('objects',{}).get('evaluator',{}))
def econ(z):
    e=eval_report(z);a=e.get('active',{});d=e.get('selection')
    s=dict(mode=z['mode'],cpu_s=z['cpu_ns']/1e9,train_s=z.get('train_cpu_ns',0)/1e9,holdout_s=z.get('holdout_cpu_ns',0)/1e9,
        hits=a.get('counts',{}).get('cross_hits',0),projected_hits=a.get('factor_counts',{}).get('projected_cross_hits',0),
        guard_fallback=a.get('factor_counts',{}).get('guard_fallback',0),names=len(d['selected']) if d else 0)
    if z['mode']=='v155':
        names,certs=F.replay(e)
        s.update(factors=len(certs),discovered=len(R.decode(e['profile']['certificates'])),
                 projected_paths=[(c[1][1],tuple(x[1:] for x in c[2])) for c in certs])
    elif z['mode']=='v154':replay_decision(d)
    return s
def main():
    f=config();out={}
    for file in ('diagnostic_freeze.txt','implementation_freeze.txt'):
        for line in (ROOT/file).read_text().splitlines():
            d,p=line.split();assert d==digest(Path(p)),p
    for tag in ('direct','workflow','live_transfer','semantic_gap'):
        data=read(ROOT/(tag+'.json'))
        if type(data) is list:data={tag:data}
        for k,zs in data.items():
            for z in zs:
                assert_parity(z,zs[0],('values',))
                if 'events' in z:assert_parity(z,zs[0],('events','snapshot','work'))
            out[k]=[dict(tag=z.get('tag',k),**econ(z)) for z in zs]
            print(k,[(x['tag'],x['mode'],round(x['cpu_s'],4),x['hits'],x.get('factors')) for x in out[k]])
    for tag in f['lane_groups']:
        z=read(ROOT/(tag+'_v155.json'))
        prior=ROOT/(tag+'_wire.json') if tag=='fresh_quad_parity' else Path('runs/v154_development')/(tag+'_adaptive.json')
        c=read(prior)
        assert_parity(z,c,('steps','decisions','proofs','checked','results','events','gates','fusions','final_rows','task_count','name','learned_calls','work_rows','work_evaluation','work_events','evidence_rows'))
        e=eval_report(z);names,certs=F.replay(e)
        out[tag]=dict(cpu_s=z['graph_cpu_ns']/1e9,control_s=c['graph_cpu_ns']/1e9,events=len(z['events']),trials=z['phases'][-1]['spent'],
                      best=M.score(z['phases'][-1]['best']),proofs=z['unique_proofs'],reused=z['reused_proofs'],fusions=len(z['fusions']),
                      names=len(names),factors=len(certs),discovered=len(R.decode(e['profile']['certificates'])),
                      meta_events=len(e['selection']['events']),hits=e['active']['counts'].get('cross_hits',0))
        print(tag,out[tag])
    z=read(ROOT/'workflow_adaptive.json');c=read(Path('runs/v146_development/workflow_extension.json'))
    assert_parity(z,c,('events','work','sources','workflows','selected'));e=eval_report(z);names,certs=F.replay(e)
    out['self_workflow']=dict(cpu_s=z['cpu_ns']/1e9,events=len(z['events']),names=len(names),factors=len(certs),
                              hits=e['active']['counts'].get('cross_hits',0),meta_events=len(e['selection']['events']))
    print('self_workflow',out['self_workflow'])
    save(ROOT/'summary.json',out)
if __name__=='__main__':main()

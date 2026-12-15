"""Summarize frozen observations; replay every meta task on its recorded
evidence, not today's noisy process-CPU measurements."""
from v154_experiment import *
from psolve import symbolic_control as M
def report_eval(z):
    return z.get('evaluator',z.get('objects',{}).get('evaluator',{}))
def econ(z):
    e=report_eval(z);d=e.get('selection')
    r=dict(mode=z['mode'],cpu_s=z['cpu_ns']/1e9,train_s=z.get('train_cpu_ns',0)/1e9,
           holdout_s=z.get('holdout_cpu_ns',0)/1e9,cross_hits=e.get('active',e).get('counts',{}).get('cross_hits',0))
    if d:
        replay_decision(d)
        r.update(names=len(d['selected']),selection_s=d['cpu_ns']/1e9,meta_events=len(d['events']),
                 selected_regions=[(n[1][1],n[2],n[3]) for n in R.decode(d['names'])],
                 selected_evidence=[x for x in R.decode(d['rows']) if x[0] in d['selected']])
    return r
def main():
    p=protocol();out={}
    for file in ('diagnostic_freeze.txt','implementation_freeze.txt'):
        for line in (ROOT/file).read_text().splitlines():
            d,z=line.split();assert d==digest(Path(z)),z
    for tag in ('direct','workflow','null','projection_gap'):
        data=read(ROOT/(tag+'.json'))
        if type(data) is list:data={tag:data}
        for k,zs in data.items():
            for z in zs:
                assert_parity(z,zs[0],('values',))
                if 'events' in z:assert_parity(z,zs[0],('events','snapshot','work'))
            out[k]=[econ(z) for z in zs]
            if tag=='projection_gap':
                for s,z in zip(out[k],zs):s['tag']=z['tag']
            print(k,[(x.get('tag',''),x['mode'],round(x['cpu_s'],4),x.get('names'),x['cross_hits']) for x in out[k]])
    for tag in p['lane_groups']:
        z=read(ROOT/(tag+'_adaptive.json'));e=report_eval(z);d=e['selection'];replay_decision(d)
        prior=(ROOT/(tag+'_wire.json') if tag=='fresh_quad_weighted' else Path('runs/v153_development')/(tag+('_shared.json' if tag=='old_null' else '_coarse.json')))
        control=read(prior)
        assert_parity(z,control,('steps','decisions','proofs','checked','results','events','gates','fusions','final_rows','task_count','name','learned_calls','work_rows','work_evaluation','work_events','evidence_rows'))
        out[tag]=dict(cpu_s=z['graph_cpu_ns']/1e9,control_s=control['graph_cpu_ns']/1e9,events=len(z['events']),meta_events=len(d['events']),names=len(d['selected']),
                      best=M.score(z['phases'][-1]['best']),trials=z['phases'][-1]['spent'],unique_proofs=z['unique_proofs'],reused_proofs=z['reused_proofs'],fusions=len(z['fusions']),selection_s=d['cpu_ns']/1e9,
                      cross_hits=e['active']['counts'].get('cross_hits',0))
        print(tag,out[tag])
    z=read(ROOT/'workflow_adaptive.json');c=read(Path('runs/v146_development/workflow_extension.json'))
    assert_parity(z,c,('events','work','sources','workflows','selected'));e=report_eval(z);d=e['selection'];replay_decision(d)
    out['self_workflow']=dict(cpu_s=z['cpu_ns']/1e9,events=len(z['events']),names=len(d['selected']),meta_events=len(d['events']),cross_hits=e['active']['counts'].get('cross_hits',0))
    print('self_workflow',out['self_workflow'])
    save(ROOT/'summary.json',out)
if __name__=='__main__':main()

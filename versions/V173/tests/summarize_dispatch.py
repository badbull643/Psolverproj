"""Deterministic probe and numerical regression summaries."""
import json,collections
from pathlib import Path
ROOT=Path('runs/v132_development')
def main():
    x=json.loads((ROOT/'dispatch_experiment.json').read_text())
    def metrics(r):
        s=r['stats'];d=s.get('dispatch',{})
        return dict(status=r['status'],score=r['score'],trials=s['trials'],leaf_trials=s['leaf_trials'],guard_trials=d.get('guard_trials',0),
             charged_probes=s['trials']+s['leaf_trials']+d.get('guard_trials',0),expanded=s['expanded'],index_lookups=d.get('index_lookups',0),
             indexed_features=d.get('indexed_features',0),closure_checks=d.get('closure_checks',0),static_pruned=d.get('static_pruned_definitions',0),reasons=s['reasons'])
    rows=[];portfolios=[];grammars=[]
    from psolve import agenda_curriculum as C,definitions as D,curriculum as U
    for row in x['rounds']:
        p=row['portfolio'];valid=sum(z['metrics']['negative_proofs']==z['metrics']['negative_budget_open']==0 for z in p['records'])
        d,g,defs,t,lim=C.decode(row['portfolio_descriptor']);chosen=p['selected']
        grammars.append(dict(round=row['round'],grammar=U.with_definitions(g,tuple(defs[i] for i in chosen['indices']) if chosen else ()).to_data()))
        portfolios.append(dict(round=row['round'],evaluated=len(p['records']),eligible=valid,selected=chosen['indices'] if chosen else None,selected_metrics=chosen['metrics'] if chosen else None))
        for a in row['transfer']:
            rows.append(dict(name=a['name'],positive=a['learned']['task']['positive'],
                 legacy_baseline=metrics(a['baseline']['modes'][0]['report']),dispatched_baseline=metrics(a['baseline']['modes'][1]['report']),
                 legacy_learned=metrics(a['learned']['modes'][0]['report']),dispatched_learned=metrics(a['learned']['modes'][1]['report']),
                 selected_agenda=metrics(a['agenda_selected']['report'])))
    stress=[dict(name=a['task']['name'],distractors=a['distractors'],positive=a['task']['positive'],legacy=metrics(a['modes'][0]['report']),dispatch=metrics(a['modes'][1]['report'])) for a in x['stress']]
    a=json.loads(Path('runs/v131_development/v131_small.json').read_text());b=json.loads((ROOT/'v132_small.json').read_text())
    assert [(z['id'],z.get('cap')) for z in a]==[(z['id'],z.get('cap')) for z in b]
    changes=[dict(id=v['id'],cap=v.get('cap'),before_status=v['status'],before_value=v.get('value'),after_status=w['status'],after_value=w.get('value')) for v,w in zip(a,b) if v['status']!=w['status'] or v.get('value')!=w.get('value')]
    totals={k:{key:sum(r[k][key] for r in rows) for key in ('trials','charged_probes','expanded','index_lookups','indexed_features','closure_checks')} for k in ('legacy_baseline','dispatched_baseline','legacy_learned','dispatched_learned','selected_agenda')}
    result=dict(portfolios=portfolios,transfer=rows,totals=totals,stress=stress,numerical=dict(v131=collections.Counter(z['status'] for z in a),v132=collections.Counter(z['status'] for z in b),
                joint_done=sum(v['status']==w['status']=='done' for v,w in zip(a,b)),joint_agree=sum(v['status']==w['status']=='done' and v.get('value')==w.get('value') for v,w in zip(a,b)),changes=changes))
    (ROOT/'summary.json').write_text(json.dumps(result,indent=2));(ROOT/'agenda_selected_grammars.json').write_text(json.dumps(grammars,indent=2))
    print(json.dumps(totals,indent=2));print(result['numerical'])
if __name__=='__main__':main()

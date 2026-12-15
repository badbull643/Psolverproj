"""Summarize actual and conservative objective work separately."""
import json,collections
from pathlib import Path
from psolve import strategy as Q
ROOT=Path('runs/v133_development')
def main():
    x=json.loads((ROOT/'strategy_experiment.json').read_text());rows=x['transfer'];result={}
    for mode in (*Q.MODES,'adaptive'):
        ev=[a['adaptive'] if mode=='adaptive' else a['modes'][mode] for a in rows]
        result[mode]=dict(all=Q.metrics(ev),positive=Q.metrics([r for r in ev if r['task']['positive']]),negative=Q.metrics([r for r in ev if not r['task']['positive']]))
    a=json.loads(Path('runs/v132_development/v132_small.json').read_text());b=json.loads((ROOT/'v133_small.json').read_text())
    assert [(z['id'],z.get('cap')) for z in a]==[(z['id'],z.get('cap')) for z in b]
    numerical=dict(v132=collections.Counter(z['status'] for z in a),v133=collections.Counter(z['status'] for z in b),
        joint_done=sum(v['status']==w['status']=='done' for v,w in zip(a,b)),joint_agree=sum(v['status']==w['status']=='done' and v.get('value')==w.get('value') for v,w in zip(a,b)),
        changes=[dict(id=v['id'],cap=v.get('cap'),before_status=v['status'],before_value=v.get('value'),after_status=w['status'],after_value=w.get('value')) for v,w in zip(a,b) if v['status']!=w['status'] or v.get('value')!=w.get('value')])
    out=dict(transfer=result,selected=x['report']['selected'],candidate_validation=[dict(name=r['name'],policy=r['policy'],metrics=r['validation']) for r in x['report']['records']],
         decisions=[dict(name=r['task']['name'],positive=r['task']['positive'],preferred=r['adaptive']['preferred'],explicit_route=r['adaptive']['explicit_route'],attempts=[a['mode'] for a in r['adaptive']['attempts']],status=r['adaptive']['status'],probes=Q.metrics([r['adaptive']])['charged_probes']) for r in rows],numerical=numerical)
    (ROOT/'summary.json').write_text(json.dumps(out,indent=2));print(json.dumps(numerical,indent=2))
if __name__=='__main__':main()

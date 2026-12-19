"""Reproduce aggregate observations, transfer differences and numerical regression."""
import json,collections
from pathlib import Path
from psolve import action_learning as W,strategy as Q
ROOT=Path('runs/v134_development')
def main():
    x=json.loads((ROOT/'action_experiment.json').read_text());g,tr,val,lim=W.decode(x['descriptor']);rows=x['transfer'];fresh=tuple(Q.Task.from_data(r['task']) for r in rows)
    metrics={n:W.metrics(fresh,[r['runs'][n] for r in rows],lim) for n in x['profiles']}
    def probes(r):
        s=r['report']['stats'];return s['trials']+s['leaf_trials']+s.get('dispatch',{}).get('guard_trials',0)
    diffs=[dict(name=r['task']['name'],positive=r['task']['positive'],baseline=probes(r['runs']['baseline']),selected=probes(r['runs']['selected']),status=r['runs']['selected']['report']['status'],baseline_steps=r['runs']['baseline']['report']['score'],selected_steps=r['runs']['selected']['report']['score']) for r in rows]
    a=json.loads(Path('runs/v133_development/v133_small.json').read_text());b=json.loads((ROOT/'v134_small.json').read_text())
    assert [(z['id'],z.get('cap')) for z in a]==[(z['id'],z.get('cap')) for z in b]
    numerical=dict(v133=collections.Counter(z['status'] for z in a),v134=collections.Counter(z['status'] for z in b),
        joint_done=sum(v['status']==w['status']=='done' for v,w in zip(a,b)),joint_agree=sum(v['status']==w['status']=='done' and v.get('value')==w.get('value') for v,w in zip(a,b)),
        changes=[dict(id=v['id'],cap=v.get('cap'),before_status=v['status'],before_value=v.get('value'),after_status=w['status'],after_value=w.get('value')) for v,w in zip(a,b) if v['status']!=w['status'] or v.get('value')!=w.get('value')])
    p=x['report']['selected']['profile'];out=dict(selected=x['report']['selected']['name'],action_rewards=len(p['actions']) if p else 0,goal_rewards=len(p['goals']) if p else 0,
        validation=[dict(name=r['name'],metrics=r['metrics']) for r in x['report']['records']],transfer=metrics,task_differences=diffs,numerical=numerical)
    (ROOT/'summary.json').write_text(json.dumps(out,indent=2));print(json.dumps(numerical,indent=2))
if __name__=='__main__':main()

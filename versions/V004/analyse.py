"""Audit local V4 outputs without running a model. Usage: python analyse.py [folder]."""
import json,sys
from pathlib import Path
from v4 import ROOT,protocol,validate_saved,summarize
from v3_reference import sha
from proof import direct

def analyse(folder):
 p=protocol();folder=Path(folder);rows=[json.loads(l) for l in (folder/'v4_local_generations.jsonl').read_text().splitlines()];m=json.loads((folder/'v4_local_manifest.json').read_text());s=json.loads((folder/'v4_local_summary.json').read_text())
 assert m['gguf_sha256']==p['expected_gguf'];assert m['protocol_sha256']==sha(ROOT/'protocol.json');assert m['runner_sha256']==sha(ROOT/'v4.py');assert m['proof_sha256']==sha(ROOT/'proof.py');assert len(m['token_ids'])==8 and len(set(m['token_ids']))==8
 validate_saved(rows,p);assert summarize(rows)==s
 reference={t['id']:direct(t) for t in p['tasks']};optimal={q['task']:q['minimum_actions'] for q in json.loads((ROOT/'verification.json').read_text())['proof_state_graph']}
 for r in rows:
  k=r['verdict']['status'];assert k=='unknown' or (k=='possible')==bool(reference[r['task']]['solutions'])
 by={(r['task'],r['arm']):r for r in rows};complete=[t['id'] for t in p['tasks'] if all((t['id'],a) in by for a in ('A','B','C','D'))];matched=[r for r in rows if r['task'] in complete];comparisons={}
 for a,b in [('C','B'),('D','C')]:
  wins=losses=ties=0
  for t in complete:
   x=by[t,a]['verdict']['status']!='unknown';y=by[t,b]['verdict']['status']!='unknown';wins+=x and not y;losses+=y and not x;ties+=x==y
  comparisons[a+'_vs_'+b]={'wins':wins,'losses':losses,'ties':ties}
 out={'verified_rows':len(rows),'expected_rows':len(p['schedule']),'complete_tasks':complete,'matched_summary':summarize(matched),'paired_success':comparisons,'per_run':[dict(task=r['task'],arm=r['arm'],status=r['verdict']['status'],actions=len(r['plan']),executed=len(r['events']),optimal_actions=optimal[r['task']],model_queries=r['model_queries'],noops=r['noops'],zero_gain=r['zero_gain'],forced=r['forced'],engine_ns=r['engine_ns'],model_ns=r['model_ns'],backend_eval_tokens=r['backend_eval_tokens'],wall_ns=r['wall_ns']) for r in rows],'manifest':m}
 f=folder/'v4_local_solver.json'
 if f.exists():
  q=json.loads(f.read_text());H={r['task']:r for r in q['planner_runs'] if r['arm']=='H'}
  # Recompute reference model-free plans; do not trust supplied timings as independent evidence.
  from v4 import run_one
  for t in p['tasks']:
   expected=run_one(t,'H',42000+int(t['id'][1:]),p['budget'],weight=p['heuristic_weight']);r=H[t['id']]
   assert expected['plan']==r['plan'] and expected['verdict']==r['verdict']
  out['local_solver_summary']=q['planner_summary'];out['D_vs_H']=[{'task':t,'D':by[t,'D']['verdict']['status'],'H':H[t]['verdict']['status'],'D_actions':len(by[t,'D']['plan']),'H_actions':len(H[t]['plan'])} for t in complete]
 return out
if __name__=='__main__':
 folder=Path(sys.argv[1]) if len(sys.argv)>1 else ROOT;o=analyse(folder);(folder/'v4_analysis.json').write_text(json.dumps(o,indent=2));print(json.dumps(o,indent=2))

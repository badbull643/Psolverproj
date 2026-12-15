from pathlib import Path
import json
R=Path('runs/v153_development');P=Path('runs/v152_development')
def load(p):return json.loads(p.read_text())
def row(z):
 e=z.get('objects',{}).get('evaluator',{});c=e.get('counts',{})
 return dict(graph_s=z['graph_cpu_ns']/1e9,events=len(z['events']),trials=z['phases'][-1]['spent'],stop=z['phases'][-1]['stop'],
             unique_proofs=z['unique_proofs'],reused_proofs=z['reused_proofs'],eval_s=e.get('cpu_ns',0)/1e9,
             evaluations=c.get('evaluations'),root_plans=c.get('root_plans'),plan_hits=c.get('root_plan_hits'),requests=c.get('requests'),
             computations=c.get('computations'),cross_hits=c.get('cross_hits',0),local_hits=c.get('local_hits',0),fallback=c.get('fallback',0),results=z['results'])
def diag(z):
 e=z.get('eval') or z.get('objects',{}).get('evaluator',{});c=e.get('counts',{})
 return dict(mode=z['mode'] if 'mode' in z else None,cpu_s=z['cpu_ns']/1e9,events=len(z.get('events',[])),counts=c)
def main():
 f=load(Path('tests/fixtures/v153_evaluation.json'));out={}
 for g in f['groups']:
  t=g['tag'];z={}
  if 'prior' in g:z['historical_v152']=row(load(P/(g['prior']+('_templates.json' if g.get('templates') else '_refs.json'))))
  for mode in ('wire','shared','coarse','plan','root','term_only','fallback'):
   p=R/(t+'_'+mode+'.json')
   if p.exists():z[mode]=row(load(p))
  out[t]=z
 for k in ('math','math_coarse','exposure'):
  out[k]={t:[diag(v) for v in zs] for t,zs in load(R/(k+'.json')).items()}
 for k in ('generic','generic_coarse','heldout'):out[k]=[diag(v) for v in load(R/(k+'.json'))]
 out['workflow']={m:diag(load(R/('workflow_'+m+'.json'))) for m in ('wire','shared','coarse')}
 (R/'summary.json').write_text(json.dumps(out,indent=2)+'\n')
 for tag,z in out.items():
  if tag in [g['tag'] for g in f['groups']]:print(tag,[(k,round(v['graph_s'],3),v['events'],v['computations'],v['cross_hits']) for k,v in z.items()])
if __name__=='__main__':main()

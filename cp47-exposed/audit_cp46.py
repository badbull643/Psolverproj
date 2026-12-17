"""Retrospective CP46 route lifecycle; never accessed by the candidate."""
import json,sys,collections
from pathlib import Path
root=Path(__file__).resolve().parents[1]/'cp46-exposed'
sys.path.insert(0,str(root/'stage/source'))
from psolve import base_objects as O,construction_learning as CL,scoped_proof as C,residual_unified as U
import time
records={};last=None
for l in (root/'out/events.jsonl').open('rb'):
 if b'"branch":8,' not in l and b'"branch":9,' not in l:continue
 z=json.loads(l);e=z['event']
 if e.get('status')!='curriculum_engine_event':continue
 b=e['branch'];v=e['event'];s=v['status']
 if b!=last:
  a=O.Arena();last=b;out=records.setdefault(b,dict(counts=collections.Counter(),target=None,lifecycle=[],premises=[]));ids={};seen={};offer=None
 out['counts'][s]+=1
 if s=='goal_revision_proposed':
  offer=a.unpack(v['offer']);task,d,recipe,key,edge,i=offer.args
  out['target']=O.show(recipe.args[1]);out['offer_index']=z['index'];out['premises']=[dict(task=O.show(q),prior_status=seen.get(q)) for q in edge.args[2].args];ids[key.args[0].atom]=True
 if s in ('task_checked_result','task_bounded_unresolved','task_reopened','task_abandoned_unneeded'):
  t=a.unpack(v['task']);seen[t]=(s,z['index'])
  if offer and t in offer.args[4].args[2].args:out['lifecycle'].append(dict(index=z['index'],status=s,task=O.show(t),reason=v.get('reason')))
 if 'worklet' in v and offer and v['worklet'] in ids:
  out['lifecycle'].append(dict(index=z['index'],status=s,detail={k:v[k] for k in ('paid','reason','kind','lane','outcome') if k in v},dependency=O.show(a.unpack(v['dependency'])) if 'dependency' in v else None))
 if s=='goal_revision_used' and offer and a.unpack(v['evidence']).args[0] is offer:out['lifecycle'].append(dict(index=z['index'],status=s))
for b,r in records.items():
 r['counts']={x:r['counts'][x] for x in ('worklet_slice','task_checked_result','task_reopened','acquired_program_rejected','goal_revision_proposed','goal_revision_used','construction_choice_proposed','construction_choice_used')}
print(json.dumps(records,indent=2))

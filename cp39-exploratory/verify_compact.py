"""Replay compact certificates and training constructor origins without raw logs."""
import json,sys,time,hashlib
from pathlib import Path
root=Path(__file__).resolve().parent
sys.path.insert(0,str(root.parent/'v212_self_application'/'strict_source'))
from psolve import worker,mission,base_engine as B,base_objects as O,residual_unified as U,scoped_proof as C,construction_learning as CL
def read(name):return json.loads((root/name).read_bytes())
data=read('PROOF_ARCHIVE.json');plan=read('plan.json');summary=read('SUMMARY.json');commit=read('commitment.json')
assert worker.source_hash()==data['source_sha256']==commit['source_sha256']
assert hashlib.sha256((root/'plan.json').read_bytes()).hexdigest()==commit['plan_sha256']
assert hashlib.sha256((root/'commitment.json').read_bytes()).hexdigest()==summary['commitment_sha256']
a=O.Arena();m=U.Meter(160_000_000,time.monotonic()+120);seen=set();training=set()
for row in data['proofs']:
 claim=row['claim'];identity=(row['case'],row.get('branch'))
 assert identity not in seen;seen.add(identity)
 if row['case']=='curriculum':
  report=next(x for x in summary['curriculum']['branches'] if x['branch']==row['branch'])
  assert report['outcome']=='certified' and claim==plan['curriculum']['tasks'][report['claim_ordinal']]['mission']
 else:
  index=int(row['case'].split('-')[-1])-1
  assert summary['cold'][index]['certified'] and claim==plan['cold'][index]
 t=B.mission_task(a,mission.normalize(claim));g,p=O.need(t,'task/evaluate',2);g=B.freeze_params(a,g,a.value(p));proof=a.unpack(row['certificate'])
 assert worker.replay_claim(a,m,g,proof)
 if row['case']=='curriculum':
  assert a.unpack(row['task']) is C.task(a,g)
  if report['role']=='train':training.add(proof)
expected={(x['case'],None) for x in summary['cold'] if x['certified']}|{('curriculum',x['branch']) for x in summary['curriculum']['branches'] if x['outcome']=='certified'}
assert expected==seen
examples,entries=CL.verify_catalogue(a,m,a.unpack(data['construction_catalogue']),64)
assert set(examples)==training and len(entries)==summary['curriculum']['construction_definitions']
print(json.dumps(dict(certificates=len(seen),checked_training_examples=len(examples),checked_construction_origins=len(entries),source=worker.source_hash(),raw_log_replay=False,exploratory_only=True,paid=m.paid),indent=2))

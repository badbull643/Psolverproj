"""Developer-visible exploratory launcher. NOT the isolated campaign controller."""
import json,sys,subprocess,time,os,concurrent.futures
from pathlib import Path
root=Path(__file__).resolve().parent
project=root.parent/'v212_self_application'
sys.path.insert(0,str(project/'engineering'))
import candidate_readiness as CR
c=CR.read(root/'commitment.json');expected=sys.argv[1]
assert CR.sha((root/'commitment.json').read_bytes())==expected
for file,key in [('plan.json','plan_sha256'),('references.json','reference_sha256'),('configurations.json','configurations_sha256'),('run.py','runner_sha256'),('replay.py','replay_sha256')]:
 assert CR.sha((root/file).read_bytes())==c[key]
out=root/'out';out.mkdir(exist_ok=False)
def run(row):
 name=row['case'];stage=root/'cases'/name;dest=out/name;dest.mkdir()
 manifest=CR.check(stage,row['stage_sha256']);assert manifest['identity']['source']==c['source_sha256']
 curr=name=='curriculum';cfg=CR.read(stage/'config.json')
 module='psolve.curriculum_worker' if curr else 'psolve.worker'
 code='import sys,runpy;sys.path.insert(0,sys.argv.pop(1));runpy.run_module('+repr(module)+',run_name="__main__")'
 cmd=[sys.executable,'-I','-B','-S','-c',code,str(stage/'source'),'--input',str(stage/'input.json'),'--config',str(stage/'config.json'),'--directory',str(dest)]
 if curr:cmd+=c['curriculum_worker_options']
 print('Starting',name,flush=True);start=time.monotonic()
 r=dict(row)
 with (dest/'stdout.log').open('w') as so,(dest/'stderr.log').open('w') as se:
  try:r['exit_code']=subprocess.run(cmd,cwd=dest,stdout=so,stderr=se,stdin=subprocess.DEVNULL,env={'PATH':'/usr/bin:/bin'},timeout=cfg['wall_seconds']+20).returncode
  except subprocess.TimeoutExpired:r.update(exit_code=None,timeout=True)
 r['elapsed_seconds']=round(time.monotonic()-start,3)
 if (dest/'result.json').exists():
  raw=CR.read(dest/'result.json');r.update(worker_status=raw['status'],paid=raw.get('paid'),reason=raw.get('reason'))
  try:
   result=subprocess.run([sys.executable,'-I','-B','-S',str(root/'replay.py'),str(stage),str(dest),json.dumps(c['replay_limits'])],capture_output=True,text=True,stdin=subprocess.DEVNULL,env={'PATH':'/usr/bin:/bin'},timeout=120)
   if result.returncode!=0:raise ValueError(result.stderr[-1800:])
   a=json.loads(result.stdout);CR.save(dest/'replay.json',a)
   r.update(replay_status=a['status'],proofs_replayed=a['proofs_replayed'],empty_start_verified=a['empty_startup_verified'])
  except Exception as exc:r.update(replay_status='failed',replay_error=str(exc))
 CR.save(dest/'case-summary.json',r)
 print('Finished',name,{k:v for k,v in r.items() if k!='stage_sha256'},flush=True)
 return r
# Independent cold processes can run alongside one curriculum process.
with concurrent.futures.ThreadPoolExecutor(max_workers=2) as pool:
 futures={pool.submit(run,row):row for row in [c['cases'][-1],*c['cases'][:-1]]}
 for future in concurrent.futures.as_completed(futures):future.result()
CR.save(root/'results.json',[CR.read(out/row['case']/'case-summary.json') for row in c['cases']])

"""Disclosed exploratory research only. No formal isolation or custody claim."""
import json,sys,subprocess,time,hashlib,os
from pathlib import Path
root=Path(__file__).resolve().parent
project=root.parent/'v212_self_application'
sys.path.insert(0,str(project/'engineering'))
import candidate_readiness as CR
import discovery_campaign as DC
f=DC.freeze()
plan=root/'plan.json'
cold,curr=DC.validate_plan(CR.read(plan),f)
cases=root/'cases'; cases.mkdir()
out=root/'out';out.mkdir()
results=[]
for name,data in zip(DC.case_ids(f),cold+[curr]):
    iscurr=name=='curriculum'
    mode='curriculum' if iscurr else 'cold'
    inp=root/'stage-input.json'; cfg=root/'stage-config.json'
    CR.save(inp,data); CR.save(cfg,f[mode+'_config'])
    sha=CR.prepare(cases/name,inp,cfg,mode=mode)
    results.append(dict(case=name,stage_sha256=sha))
inp.unlink();cfg.unlink()
CR.save(root/'exploratory-commitment.json',dict(exploratory_only=True,independent_custody=False,network_isolation=False,primary_discovery=False,source_sha256=f['source_sha256'],candidate_sha256=DC.FREEZE_SHA,tooling_sha256=DC.tooling_sha(),plan_sha256=CR.sha(plan.read_bytes()),run_script_sha256=CR.sha(Path(__file__).read_bytes()),cases=results))
print('Pre-execution commitment',CR.sha((root/'exploratory-commitment.json').read_bytes()),flush=True)
for row in results:
    name=row['case']; stage=cases/name; dest=out/name; dest.mkdir()
    CR.check(stage,row['stage_sha256'])
    mode='curriculum' if name=='curriculum' else 'cold'
    module='psolve.curriculum_worker' if mode=='curriculum' else 'psolve.worker'
    code='import sys,runpy;sys.path.insert(0,sys.argv.pop(1));runpy.run_module('+repr(module)+',run_name="__main__")'
    command=[sys.executable,'-I','-B','-S','-c',code,str(stage/'source'),'--input',str(stage/'input.json'),'--config',str(stage/'config.json'),'--directory',str(dest)]
    print('Starting',name,flush=True)
    start=time.monotonic()
    with (dest/'stdout.log').open('w') as stdout,(dest/'stderr.log').open('w') as stderr:
        try:
            p=subprocess.run(command,cwd=dest,stdout=stdout,stderr=stderr,stdin=subprocess.DEVNULL,env={'PATH':'/usr/bin:/bin'},timeout=f[mode+'_config']['wall_seconds']+30)
            row['exit_code']=p.returncode
        except subprocess.TimeoutExpired:
            row['exit_code']=None;row['timeout']=True
    row['elapsed_seconds']=round(time.monotonic()-start,3)
    if (dest/'result.json').exists():
        r=CR.read(dest/'result.json')
        row.update(worker_status=r['status'],paid=r.get('paid'),reason=r.get('reason'))
        try:
            a=DC.replay_case(stage,row['stage_sha256'],dest,f['verifier'])
            CR.save(dest/'replay.json',a)
            row.update(replay_status=a['status'],proofs_replayed=a['proofs_replayed'],empty_start_verified=a['empty_startup_verified'])
        except Exception as e:
            row.update(replay_status='failed',replay_error=str(e))
    CR.save(root/'results.json',results)
    print(name,{k:v for k,v in row.items() if k!='stage_sha256'},flush=True)

import json,shutil,subprocess,sys,tempfile,time,os
from pathlib import Path
root=Path(__file__).resolve().parents[1]
for version in ('v177','v178'):
 for budget in (6,15):
  out=root/'regression'/'D3_repeat'/version/str(budget);out.mkdir(parents=True,exist_ok=True)
  with tempfile.TemporaryDirectory() as d:
   td=Path(d);shutil.copytree(root.parent/version/'psolve',td/'psolve',ignore=shutil.ignore_patterns('__pycache__'));shutil.copy2(root/'regression/inputs/fresh/D3.py',td/'problem.py')
   cmd=[sys.executable,'-m','psolve.run','problem.py','--mode','full','--budget',str(budget),'--seed','17701','--out',str(out/'answer.json'),'--library',str(out/'library.json')]
   start=time.monotonic();env=dict(os.environ,PYTHONPATH=str(td),PYTHONDONTWRITEBYTECODE='1',TMPDIR=str(td),OPENBLAS_NUM_THREADS='1',OMP_NUM_THREADS='1')
   with (out/'stdout.log').open('w') as so,(out/'stderr.log').open('w') as se:
    try:p=subprocess.run(cmd,cwd=td,env=env,stdout=so,stderr=se,timeout=budget+6);rc=p.returncode
    except subprocess.TimeoutExpired:rc='timeout'
   (out/'process.json').write_text(json.dumps(dict(elapsed=time.monotonic()-start,exit_code=rc,cmd=cmd),indent=1))
   a=json.loads((out/'answer.json').read_text()) if (out/'answer.json').exists() else {}
   print(version,budget,rc,a.get('evidence_status'),a.get('answer'),flush=True)

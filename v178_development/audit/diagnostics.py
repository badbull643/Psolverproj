"""Post-primary diagnostics: fresh runs, same earlier catalogues, higher cap/depth only."""
from pathlib import Path
import json,subprocess,os,sys,time,concurrent.futures,shutil
ROOT=Path(__file__).resolve().parents[1]
def run(job):
    mode,i,trial,depth=job
    path=ROOT/'diagnostics'/mode/i;path.mkdir(parents=True,exist_ok=True)
    task=json.loads((ROOT/'cases'/(i+'.json')).read_text())
    if depth:task['max_depth']=depth
    (path/'problem.json').write_text(json.dumps(task,indent=1))
    shutil.copy2(ROOT/'results'/mode/i/'before.json',path/'before.json')
    shutil.copy2(path/'before.json',path/'library.json')
    cmd=[sys.executable,'-m','psolve.run',str(path/'problem.json'),'--grammar-mode',mode,'--budget','15','--grammar-trials',str(trial),'--grammar-cost','7','--grammar-library',str(path/'library.json'),'--out',str(path/'answer.json')]
    t=time.monotonic()
    with (path/'stdout.log').open('w') as a,(path/'stderr.log').open('w') as b:
        p=subprocess.run(cmd,cwd=ROOT,stdout=a,stderr=b,timeout=23)
    (path/'process.json').write_text(json.dumps(dict(seconds=time.monotonic()-t,exit_code=p.returncode,cmd=cmd),indent=1))
    r=json.loads((path/'answer.json').read_text());print(mode,i,trial,depth,r['status'],r['stats'],(r['certificate'] or {}).get('used_names'),flush=True)
if __name__=='__main__':
    jobs=[('fixed',i,300000,None) for i in ('05','06','10','11','20')]+[('cut',i,300000,None) for i in ('10','20')]+[('fixed',i,30000,int(i)-10+2) for i in ()]+[('fixed','14',30000,4),('fixed','15',30000,6),('fixed','16',30000,8)]
    with concurrent.futures.ThreadPoolExecutor(max_workers=3) as p:list(p.map(run,jobs))

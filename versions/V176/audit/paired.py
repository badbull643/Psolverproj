"""Isolated per-process engines and temp caches. No reference access."""
import os,sys,json,concurrent.futures,shutil
from pathlib import Path
from runner import execute,ROOT,WS,SEED
from ladder import CASES
def run(co,c,arm,b,group):
    d=ROOT/group/co/c/(arm if group=='results' else str(b))
    runtime=ROOT/'runtime'/group/co/c/(arm if group=='results' else str(b))
    src=(ROOT/'baseline' if arm=='V175' else ROOT)/'psolve'
    runtime.mkdir(parents=True,exist_ok=False)
    shutil.copytree(src,runtime/'psolve',ignore=shutil.ignore_patterns('__pycache__'))
    tmp=runtime/'tmp';tmp.mkdir()
    p=ROOT/'cases'/co/(c+'.py')
    r=execute([sys.executable,'-m','psolve.run',str(p),'--budget',str(b),'--seed',str(SEED),'--out',str(d/'answer.json'),'--library',str(d/'library.json')],runtime,d,12 if b==6 else b+max(6,b*.2),{'PYTHONPATH':str(runtime),'TMPDIR':str(tmp)})
    raw=d/'runtime_artifacts';raw.mkdir()
    for f in (runtime/'psolve'/'_plans').glob('*.py'):
        if f.name!='plan_15.py' or f.read_bytes()!=(src/'_plans'/'plan_15.py').read_bytes():shutil.copy2(f,raw/f.name)
    for f in tmp.glob('psolve_struct_*.pkl'):shutil.copy2(f,raw/f.name)
    shutil.rmtree(runtime)
    return r
if __name__=='__main__':
    group=sys.argv[1]
    if group=='results':jobs=[(co,c['id'],arm,6,group) for co in ('exposed','fresh') for c in json.loads((ROOT/'cases'/co/'index.json').read_text()) for arm in ('V175','V176')]
    else:jobs=[(co,c,'V175',b,group) for b in (30,120) for co,c in CASES]
    with concurrent.futures.ThreadPoolExecutor(max_workers=4 if group=='results' else 4) as ex:
        fs={ex.submit(run,*j):j for j in jobs}
        for f in concurrent.futures.as_completed(fs):
            try:r=f.result();print(fs[f],r['status'],r['exit_code'],round(r['seconds'],3),flush=True)
            except Exception as e:print(fs[f],repr(e),flush=True)

"""Exposed diagnostic cohort fixed before V176 edits. No references accessed by solver."""
import sys,json,concurrent.futures
from pathlib import Path
from runner import execute,ROOT,WS,SEED
CASES=[('fresh',c) for c in ('N3','N4','A3','A4','C3','C4','G4','H4','L3','L4','S4','D3','D4')]+[('exposed','C6')]
def run(co,c,b):
    d=ROOT/'ladder'/co/c/str(b);p=ROOT/'cases'/co/(c+'.py');cwd=WS/'v175'
    return execute([sys.executable,'-m','psolve.run',str(p),'--budget',str(b),'--seed',str(SEED),'--out',str(d/'answer.json'),'--library',str(d/'library.json')],cwd,d,b+max(6,b*.2),{'PYTHONPATH':str(cwd)})
if __name__=='__main__':
    jobs=[(co,c,b) for b in (30,120) for co,c in CASES]
    with concurrent.futures.ThreadPoolExecutor(max_workers=5) as ex:
        fs={ex.submit(run,*j):j for j in jobs}
        for f in concurrent.futures.as_completed(fs):
            try:r=f.result();print(fs[f],r['status'],r['exit_code'],round(r['seconds'],3),flush=True)
            except Exception as e:print(fs[f],repr(e),flush=True)

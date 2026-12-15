"""Supplemental parameter-scale ladder, not part of paired 80-case score.
Same literal shape and semantics, new sizes after engine freeze; authored,
not blind. Independent explicit interface recurrence for references.
"""
import sys,shutil,json,concurrent.futures,collections
from pathlib import Path
from runner import execute,ROOT,SEED
SIZES=(12,24,42,64,96,128)
def run(n,arm):
 co=ROOT/'scale_cases';p=co/f'n{n}.py';d=ROOT/'scale_results'/f'n{n}'/arm
 runtime=ROOT/'runtime'/'scale'/f'n{n}'/arm;runtime.mkdir(parents=True,exist_ok=False)
 src=(ROOT/'baseline' if arm=='V175' else ROOT)/'psolve'
 shutil.copytree(src,runtime/'psolve',ignore=shutil.ignore_patterns('__pycache__'));tmp=runtime/'tmp';tmp.mkdir()
 z=execute([sys.executable,'-m','psolve.run',str(p),'--budget','6','--seed',str(SEED),'--out',str(d/'answer.json'),'--library',str(d/'library.json')],runtime,d,12,{'PYTHONPATH':str(runtime),'TMPDIR':str(tmp)})
 raw=d/'runtime_artifacts';raw.mkdir()
 for f in (runtime/'psolve'/'_plans').glob('*.py'):
  if f.name!='plan_15.py' or f.read_bytes()!=(src/'_plans'/'plan_15.py').read_bytes():shutil.copy2(f,raw/f.name)
 for f in tmp.glob('psolve_struct_*.pkl'):shutil.copy2(f,raw/f.name)
 shutil.rmtree(runtime);return z
def ref(n):
 states={():1}
 for i in range(n):
  nxt=collections.defaultdict(int)
  for old,nways in states.items():
   for x in (0,1):
    if x and any(len(old)>=d and old[-d] for d in (1,4)):continue
    nxt[(*old,x)[-4:]]+=nways
  states=nxt
 return sum(states.values())
if __name__=='__main__':
 p=ROOT/'scale_cases';p.mkdir()
 src=(ROOT/'cases'/'fresh'/'L3.py').read_text()
 for n in SIZES:(p/f'n{n}.py').write_text(src.replace("'n': 42",f"'n': {n}"))
 with concurrent.futures.ThreadPoolExecutor(max_workers=3) as ex:
  fs={ex.submit(run,n,a):(n,a) for n in SIZES for a in ('V175','V176')}
  for f in concurrent.futures.as_completed(fs):
   try:z=f.result();print(fs[f],z['status'],round(z['seconds'],3),flush=True)
   except Exception as e:print(fs[f],repr(e),flush=True)
 rows=[]
 for n in SIZES:
  e=ref(n)
  for a in ('V175','V176'):
   d=ROOT/'scale_results'/f'n{n}'/a;z=json.loads((d/'answer.json').read_text()) if (d/'answer.json').exists() else {};p=json.loads((d/'process.json').read_text())
   rows.append(dict(n=n,arm=a,reference=e,answer=z.get('answer'),evidence=z.get('evidence_status'),correct=z.get('answer')==e,wall=p['seconds'],cpu=p.get('cpu_user',0)+p.get('cpu_system',0),route=z.get('native_route',{}).get('route'),reason=z.get('native_route',{}).get('reason')))
 (ROOT/'scale_summary.json').write_text(json.dumps(rows,indent=1)+'\n')

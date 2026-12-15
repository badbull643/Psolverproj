import sys,shutil,json,concurrent.futures
from runner import execute,ROOT,SEED
from scale import ref
NS=(42,64,96,128)
def run(n):
 p=ROOT/'scale_cases'/f'n{n}.py';d=ROOT/'scale_long'/f'n{n}'/'V176';runtime=ROOT/'runtime'/'scale_long'/f'n{n}';runtime.mkdir(parents=True,exist_ok=False)
 src=ROOT/'psolve';shutil.copytree(src,runtime/'psolve',ignore=shutil.ignore_patterns('__pycache__'));tmp=runtime/'tmp';tmp.mkdir()
 z=execute([sys.executable,'-m','psolve.run',str(p),'--budget','30','--seed',str(SEED),'--out',str(d/'answer.json'),'--library',str(d/'library.json')],runtime,d,36,{'PYTHONPATH':str(runtime),'TMPDIR':str(tmp)})
 raw=d/'runtime_artifacts';raw.mkdir()
 for f in (runtime/'psolve'/'_plans').glob('*.py'):
  if f.name!='plan_15.py' or f.read_bytes()!=(src/'_plans'/'plan_15.py').read_bytes():shutil.copy2(f,raw/f.name)
 for f in tmp.glob('psolve_struct_*.pkl'):shutil.copy2(f,raw/f.name)
 shutil.rmtree(runtime)
 r=json.loads((d/'answer.json').read_text()) if (d/'answer.json').exists() else {};c=r.get('native_route',{}).get('certificate',{});e=ref(n)
 return dict(n=n,budget=30,answer=r.get('answer'),correct=r.get('answer')==e,reference=e,wall=z['seconds'],cpu=z.get('cpu_user',0)+z.get('cpu_system',0),route=r.get('native_route',{}).get('route'),evidence=r.get('evidence_status'),reason=r.get('native_route',{}).get('reason'),factors=c.get('factors'),transitions=c.get('transitions'),max_states=max((i[1] for i in c.get('layers',[])),default=None))
if __name__=='__main__':
 out=[]
 with concurrent.futures.ThreadPoolExecutor(max_workers=2) as ex:
  fs={ex.submit(run,n):n for n in NS}
  for f in concurrent.futures.as_completed(fs):
   try:r=f.result();out.append(r);print(r,flush=True)
   except Exception as e:print(fs[f],repr(e),flush=True)
 (ROOT/'scale_long_summary.json').write_text(json.dumps(sorted(out,key=lambda r:r['n']),indent=1)+'\n')

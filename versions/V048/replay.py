from pathlib import Path
import tempfile,sys,subprocess,shutil,json,time,resource
root=Path(__file__).resolve().parent
with tempfile.TemporaryDirectory(dir=root) as tmp:
 p=Path(tmp)
 for pat in ['*.py','*.js','page.html']:
  for x in root.glob(pat):shutil.copy(x,p)
 def run(file,*args,out=None):
  start=time.perf_counter()
  subprocess.run(['node' if file.endswith('js') else sys.executable,file,*args],cwd=p,check=True,stdout=open(p/out,'w') if out else None)
  print(file,round(time.perf_counter()-start,4),resource.getrusage(resource.RUSAGE_CHILDREN).ru_maxrss,flush=True)
 run('generate.py');run('build.py');run('bench.js');run('old.py',out='old.log')
 run('verify.py','proofs.jsonl',out='verify.log');run('summary.py',out='summary.log')
 run('parity.py');run('relations.js');run('verify.py','relations.jsonl',out='rverify.log');run('rsummary.py',out='rsummary.log')
 run('demos.js',out='demos.jsonl');run('small.js');run('controls.js')
 run('verify.py','demos.jsonl','export.json',out='checked.log')
 for name in ['tasks.jsonl','parity.jsonl','Shape_Decision_Lab_V48.html']:assert (p/name).read_bytes()==(root/name).read_bytes()
 for file in ['proofs.jsonl','relations.jsonl','demos.jsonl','export.json']:
  def rows(d):
   for row in map(json.loads,open(d/file)):
    del row['ms'];yield row
  assert list(rows(p))==list(rows(root))
 for file in ['old.log','rverify.log','verify.log']:
  def fields(d):return [x.split()[:-1] for x in open(d/file)]
  assert fields(p)==fields(root)
 def times(d):return [x[:11] for f in ['times.json','rtimes.json'] for x in json.load(open(d/f))]
 assert times(p)==times(root)
 print('matched')

from pathlib import Path
import tempfile,sys,zipfile,subprocess,json,hashlib,shutil,ast
root=Path(__file__).resolve().parent
def check(d,name):
 for l in (d/name).read_text().splitlines():
  h,n=l.split(maxsplit=1);assert hashlib.sha256((d/n).read_bytes()).hexdigest()==h
def clean(x):
 if isinstance(x,dict):return {k:clean(v) for k,v in x.items() if k!='ns' and not k.endswith('_ns')}
 if isinstance(x,list):return list(map(clean,x))
 return x
def run(d,*args):
 return subprocess.check_output([sys.executable,*args],cwd=d,text=True)
with tempfile.TemporaryDirectory(dir=root) as td:
 d=Path(td);k=d/'kit';h=d/'history'
 for dest,n in [(k,'Shape_Qwen_V50_Windows.zip'),(h,'V3_history.zip')]:
  with zipfile.ZipFile(root/n) as z:
   assert not z.testzip();z.extractall(dest)
 for name in ('DESIGN.md','DESIGN.sha256','stress.py'):shutil.copy(root/name,d/name)
 check(d,'DESIGN.sha256');check(h,'SHA256SUMS.txt')
 orig=json.loads((h/'analysis.json').read_text())
 run(h,'analyse.py','.')
 updated=json.loads((h/'analysis.json').read_text())
 for key in ('metrics','certificates','hashes','summary','trace_replays'):assert updated[key]==orig[key]
 print('Matched V3',updated['trace_replays'],updated['certificates'])
 def parse(lines):
  for line in lines[:12]:
   yield line.split()[:4],{a:v[:2] for a,v in ast.literal_eval(line[line.index('{'):]).items()}
 assert list(parse(run(k,'qwen50.py','audit').splitlines()))==list(parse((root/'baseline.log').read_text().splitlines()))
 print(run(k,'run_tests.py'))
 print(run(d,'stress.py'))
 assert clean(json.loads((d/'stress.json').read_text()))==clean(json.loads((root/'stress.json').read_text()))
 print('Matched V50 offline and stress results')

from pathlib import Path
import tempfile,sys,subprocess,zipfile,hashlib,json,shutil
R=Path(__file__).resolve().parent
if not __debug__:raise ValueError('Use without -O')
def validate(manifest,where):
 for line in (R/manifest).read_text().splitlines():
  h,f=line.split(maxsplit=1)
  assert hashlib.sha256((where/f).read_bytes()).hexdigest()==h,f
def run(folder,*args):
 return subprocess.check_output([sys.executable,*args],cwd=folder,text=True)
def strip(data):
 for r in data:r.pop('times_ns',None);r.pop('ns',None)
 return data
with tempfile.TemporaryDirectory(dir=R) as t:
 d=Path(t);kit=d/'kit'
 if (R/'SHA256SUMS.txt').exists():validate('SHA256SUMS.txt',R)
 with zipfile.ZipFile(R/'Shape_Qwen_V52_Windows.zip') as z:
  assert not z.testzip()
  z.extractall(kit)
 for n in ['PLAN.md','RESEARCH_STRATEGY_GUIDE.md','FOLLOWUP.md','bench.py','analysis.py']:shutil.copy(R/n,d)
 for n in ['PLAN','IMPLEMENTATION','FOLLOWUP']:validate(n+'.sha256',d)
 assert (kit/'RESEARCH_STRATEGY_GUIDE.md').read_bytes()==(R/'RESEARCH_STRATEGY_GUIDE.md').read_bytes()
 run(kit,'-m','compileall','-q','.')
 print(run(kit,'qwen52.py','audit'),end='');print(run(kit,'integration.py'),end='')
 run(kit,'qwen52.py','solve','--input','example.json')
 run(kit,'derive.py','example.json')
 for seed in ['520026','520048']:
  run(d,'bench.py',seed)
  def rows(p):return strip(list(map(json.loads,(p/(seed+'.jsonl')).read_bytes().splitlines())))
  assert rows(d)==rows(R)
  print(seed,'all non-timing fields matched')
 run(d,'analysis.py')
 assert strip(json.loads((d/'extension.json').read_bytes()))==strip(json.loads((R/'extension.json').read_bytes()))
 print('Exploratory extension matched. No inference.')

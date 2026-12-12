"""Offline reproduction. Run with Python 3.12, no optimisation flags."""
from pathlib import Path
from tempfile import TemporaryDirectory
import json,subprocess,sys,shutil,hashlib,zipfile
R=Path(__file__).resolve().parent
if not __debug__:raise ValueError('Use assertions')
def verify(file,root):
 for line in (R/file).read_text().splitlines():
  h,p=line.split(maxsplit=1)
  assert hashlib.sha256((root/p).read_bytes()).hexdigest()==h,p
def strip(x):
 if isinstance(x,list):return list(map(strip,x))
 if isinstance(x,dict):return {k:strip(v) for k,v in x.items() if not k.endswith('_ns')}
 return x
with TemporaryDirectory(dir=R) as tmp:
 d=Path(tmp);k=d/'kit'
 if (R/'SHA256SUMS.txt').exists():verify('SHA256SUMS.txt',R)
 with zipfile.ZipFile(R/'Shape_Qwen_V51_Windows.zip') as z:
  assert z.testzip() is None
  z.extractall(k)
 assert (k/'RESEARCH_STRATEGY_GUIDE.md').read_bytes()==(R/'RESEARCH_STRATEGY_GUIDE.md').read_bytes()
 for plan in ['TRANSFER_PLAN','TRANSFER_ATTEMPTS','PLAN']:
  shutil.copy(R/(plan+'.md'),d);verify(plan+'.sha256',d)
 def run(cwd,*args):
  return subprocess.check_output([sys.executable,*args],cwd=cwd,text=True)
 run(k,'-m','compileall','-q','.')
 print(run(k,'qwen51.py','audit'),end='')
 for name in ('benchmark','ties','sensitivity'):
  shutil.copy(R/(name+'.py'),d);run(d,name+'.py')
  def data(folder):return strip(json.loads((folder/(name+'.json')).read_bytes()))
  assert data(R)==data(d),name
  print(name,'matched all non-timing fields')
 print('Offline reproduction passed. No new model run.')

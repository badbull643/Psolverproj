"""Recompute data without overwriting the preserved run."""
from pathlib import Path
from tempfile import TemporaryDirectory
import shutil, subprocess, sys, hashlib
base=Path(__file__).resolve().parent
def verify(file):
    for line in file.read_text().splitlines():
        h,f=line.split(maxsplit=1)
        assert hashlib.sha256((base/f).read_bytes()).hexdigest()==h,f
if not __debug__:raise SystemExit('Run without -O')
for file in [*base.glob('*.sha256'),base/'SHA256SUMS.txt']:
    if file.exists():verify(file)
tasks=[('dev','study.py 3'),('main','study.py 4')]+[(x,x+'.py') for x in 'summary panels five bound opt capfive thirteen strong audit controls transfer'.split()]
with TemporaryDirectory() as d:
    tmp=Path(d)
    for fn in base.glob('*.py'):shutil.copy(fn,tmp)
    for log,cmd in tasks:
        with (tmp/(log+'.log')).open('w') as stream:
            subprocess.run([sys.executable,*cmd.split()],cwd=d,stdout=stream,check=True)
        print('ran',cmd,flush=True)
    if (tmp/'lab.py').exists():
        shutil.copy(base/'template.html',tmp)
        subprocess.run([sys.executable,'lab.py'],cwd=d,check=True)
    n=0
    for f in base.iterdir():
        if (f.suffix in ('.json','.csv','.log') and not f.name.endswith('_ns.json')) or f.name=='V56_Example_Lab.html':
            assert (tmp/f.name).read_bytes()==f.read_bytes(),f.name
            n+=1
    print('Reproduced',n,'non-timing files byte for byte')

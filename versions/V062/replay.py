from pathlib import Path
from tempfile import TemporaryDirectory
from hashlib import sha256
import subprocess,sys,shutil
B=Path(__file__).resolve().parent
if not __debug__:raise RuntimeError('Assertions required')
def verify(root,file):
    for line in file.read_text().splitlines():
        digest,f=line.split(maxsplit=1)
        assert sha256((root/f).read_bytes()).hexdigest()==digest,f
for f in [*B.glob('*.sha256'),B/'SHA256SUMS.txt']:
    if f.exists():verify(B,f)
with TemporaryDirectory() as d:
    t=Path(d)
    for f in [*B.glob('*.py'),B/'PLAN.md',B/'DESIGN.md']:shutil.copy(f,t)
    for script in ['make','fit','score','extra','recover','directions','audit']:
        with (t/(script+'.log')).open('w') as stream:subprocess.run([sys.executable,script+'.py'],cwd=t,stdout=stream,check=True)
        if script=='make':verify(t,B/'FREEZE.sha256')
        if script=='fit':verify(t,B/'MODEL.sha256')
        print('ran',script,flush=True)
    n=0
    for f in B.iterdir():
        if f.name.endswith('_ns.json') or f.suffix not in ('.json','.csv','.log'):continue
        assert (t/f.name).read_bytes()==f.read_bytes(),f.name
        n+=1
    print(n,'deterministic outputs match byte for byte')

"""Fresh reproduction in a temporary directory, leaving this checkpoint unchanged."""
from pathlib import Path
from tempfile import TemporaryDirectory
from hashlib import sha256
import sys,subprocess,shutil
B=Path(__file__).resolve().parent
if not __debug__:raise RuntimeError('Assertions required')
for manifest in [*B.glob('*.sha256'),B/'SHA256SUMS.txt']:
    if manifest.exists():
        for line in manifest.read_text().splitlines():
            h,f=line.split(maxsplit=1)
            assert sha256((B/f).read_bytes()).hexdigest()==h,f
with TemporaryDirectory() as z:
    t=Path(z)
    for f in [*B.glob('*.py'),B/'template.html',B/'v56_reps.json',B/'v56_six.json']:shutil.copy(f,t)
    for a in ['sets','linear','score','verify','structural','bridge','obstructions','lab']:
        cmd=['policies.py',a] if a in ('sets','linear') else [a+'.py']
        with (t/(a+'.log')).open('w') as h:subprocess.run([sys.executable,*cmd],cwd=t,check=True,stdout=h)
        print('Ran',a,flush=True)
    n=0
    for f in B.iterdir():
        if f.name.startswith('v56_') or f.name.endswith('_ns.json'):continue
        if f.suffix in ('.csv','.json','.log') or f.name=='V57_Operation_Lab.html':
            assert (t/f.name).read_bytes()==f.read_bytes(),f.name
            n+=1
    print('Matched',n,'non-timing outputs byte for byte')

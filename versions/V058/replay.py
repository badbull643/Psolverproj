"""Rebuild in isolation. Files in the checkpoint stay unchanged."""
import sys,shutil,subprocess,tempfile,hashlib
from pathlib import Path
B=Path(__file__).resolve().parent
if not __debug__:raise RuntimeError('Python assertions required')
def verify(root,manifest):
    for line in (B/manifest).read_text().splitlines():
        h,f=line.split(maxsplit=1)
        assert hashlib.sha256((root/f).read_bytes()).hexdigest()==h,f
for f in B.glob('*.sha256'):verify(B,f.name)
if (B/'SHA256SUMS.txt').exists():verify(B,'SHA256SUMS.txt')
with tempfile.TemporaryDirectory() as d:
    t=Path(d)
    for f in [*B.glob('*.py'),B/'template.html',B/'sets_law.json',B/'linear_law.json']:shutil.copy(f,t)
    for script in ['mine','experiment','score','lift','ternary','compress','wheel','validate','lab']:
        with (t/(script+'.log')).open('w') as out:
            subprocess.run([sys.executable,script+'.py'],cwd=t,stdout=out,check=True)
        if script=='mine':verify(t,'LAWS.sha256')
        print(script,'finished',flush=True)
    n=0
    for f in B.iterdir():
        if f.name in ('sets_law.json','linear_law.json') or f.name.endswith('_ns.json'):continue
        if f.suffix in ('.json','.csv','.log') or f.name=='V58_Contradiction_Lab.html':
            assert f.read_bytes()==(t/f.name).read_bytes(),f.name
            n+=1
    print(n,'outputs matched byte for byte')

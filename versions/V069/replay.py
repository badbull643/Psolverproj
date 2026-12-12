"""Clean replay using the standard library. Run with assertions enabled."""
import sys,subprocess,tempfile,shutil,hashlib
from pathlib import Path
if not __debug__:raise RuntimeError('enable assertions')
here=Path(__file__).resolve().parent
for p in list(here.glob('*.sha256'))+[here/'SHA256SUMS.txt']:
    if not p.exists() or p.name=='INPUTS.sha256':continue
    for line in p.read_text().splitlines():
        digest,path=line.split('  ',1)
        if hashlib.sha256((here/path).read_bytes()).hexdigest()!=digest:raise ValueError(path)
with tempfile.TemporaryDirectory() as d:
    t=Path(d)
    for f in here.iterdir():
        if f.is_file() and f.suffix in ('.py','.js','.md','.sha256','.html'):shutil.copyfile(f,t/f.name)
    shutil.copytree(here/'initial',t/'initial')
    for script in ['run','analyse','stress','audit','diagnostic','lift','audit_lift','pipeline']:
        print(script,flush=True)
        subprocess.run([sys.executable,script+'.py'],cwd=t,stdout=subprocess.DEVNULL,check=True)
    for f in here.iterdir():
        if f.suffix in ('.json','.csv') and f.name not in ('times.json','lift_times.json','aggregate.csv'):
            if (t/f.name).read_text()!=f.read_text():raise ValueError(f.name)
    if shutil.which('node'):subprocess.run(['node','test_lab.js'],check=True,cwd=t)
print('PASS. Deterministic tables, traces and audits agree. Timings and timing aggregates excluded.')

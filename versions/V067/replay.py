"""Run from an extracted checkpoint with Python 3.12 and SymPy 1.14."""
import hashlib,sys,subprocess,tempfile,shutil
from pathlib import Path
root=Path(__file__).resolve().parent
if not __debug__:raise RuntimeError('enable assertions')
for p in list(root.glob('*.sha256'))+[root/'SHA256SUMS.txt']:
    if not p.exists():continue
    for line in p.read_text().splitlines():
        digest,name=line.split('  ',1)
        if hashlib.sha256((root/name).read_bytes()).hexdigest()!=digest:raise ValueError(name)
with tempfile.TemporaryDirectory() as tmp:
    t=Path(tmp)
    for f in root.iterdir():
        if f.is_file() and f.suffix in ('.py','.md','.sha256','.js'):shutil.copyfile(f,t/f.name)
    for s in ('algebra','run','audit','constructive','explorer'):
        subprocess.run([sys.executable,s+'.py'],cwd=t,stdout=subprocess.DEVNULL,check=True)
        print(s,'OK')
    for name in ('divisors.csv','offsets.csv','results.json','certificates.json','audit.json','constructive.json','V67_Jump_Explorer.html'):
        if (t/name).read_text()!=(root/name).read_text():raise ValueError(name)
    if shutil.which('node'):subprocess.run(['node','test_chart.js'],cwd=t,check=True)
    else:print('Node unavailable, skipped chart interaction test')
print('PASS. All deterministic results and HTML agree. Timings excluded.')

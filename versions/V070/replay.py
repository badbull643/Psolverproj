"""Run from the extracted directory with normal Python assertions."""
from pathlib import Path
from hashlib import sha256
import sys,shutil,subprocess,tempfile
if not __debug__:raise ValueError('Enable assertions')
here=Path(__file__).resolve().parent
for m in list(here.glob('*.sha256'))+[here/'SHA256SUMS.txt']:
    if m.exists():
        for row in m.read_text().splitlines():
            digest,p=row.split('  ',1)
            assert sha256((here/p).read_bytes()).hexdigest()==digest,p
with tempfile.TemporaryDirectory() as td:
    out=Path(td)
    shutil.copytree(here/'inherited',out/'inherited',ignore=shutil.ignore_patterns('__pycache__'))
    for f in here.iterdir():
        if f.is_file() and f.suffix in ('.py','.html','.js'):shutil.copyfile(f,out/f.name)
    for s in ['proof','extend','follow','control','question','audit','summary','timing']:
        print(s,flush=True)
        subprocess.run([sys.executable,s+'.py'],cwd=td,check=True,stdout=subprocess.DEVNULL)
    count=0
    for f in here.iterdir():
        if f.name=='variation.py' or (f.suffix in ('.csv','.json') and not f.name.endswith('_time.json')):
            assert f.read_text()==(out/f.name).read_text(),f
            count+=1
    if shutil.which('node'):subprocess.run(['node','test.js'],cwd=td,check=True)
    print('PASS',count,'recreated code, tables and traces. Timings and console logs excluded.')

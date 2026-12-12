import sys,tempfile,subprocess,shutil,hashlib
from pathlib import Path
if not __debug__:raise RuntimeError('Use normal mode')
here=Path(__file__).resolve().parent
for f in list(here.glob('*.sha256'))+[here/'SHA256SUMS.txt']:
    if f.exists():
        for line in f.read_text().splitlines():
            h,p=line.split('  ',1)
            assert hashlib.sha256((here/p).read_bytes()).hexdigest()==h,p
with tempfile.TemporaryDirectory() as d:
    for f in here.iterdir():
        if f.suffix in ('.py','.js','.html'):shutil.copyfile(f,Path(d)/f.name)
    for s in ['run','audit','summary','secondary','audit_second']:
        print(s,flush=True)
        subprocess.run([sys.executable,s+'.py'],check=True,cwd=d,stdout=subprocess.DEVNULL)
    for f in ['inputs.json','scores.csv','solutions.json','audit.json','second.json','further.json','extra_audit.json']:
        assert (here/f).read_text()==(Path(d)/f).read_text(),f
    if shutil.which('node'):subprocess.run(['node','test.js'],cwd=d,check=True)
    print('PASS. All seven deterministic results agree. Excludes timing data and console logs.')

from pathlib import Path
import hashlib,shutil,tempfile,subprocess,sys,csv
if not __debug__:raise RuntimeError('Use Python with assertions enabled.')
root=Path(__file__).resolve().parent
for f in list(root.glob('*.sha256'))+[root/'SHA256SUMS.txt']:
    if f.exists():
        for line in f.read_text().splitlines():
            h,p=line.split('  ',1)
            assert hashlib.sha256((root/p).read_bytes()).hexdigest()==h,p
with tempfile.TemporaryDirectory() as tmp:
    d=Path(tmp)
    for f in root.iterdir():
        if f.suffix in ('.py','.html','.js'):shutil.copyfile(f,d/f.name)
    shutil.copytree(root/'inherited',d/'inherited',ignore=shutil.ignore_patterns('__pycache__'))
    for s in ['run','verify','repeat','stats','compact','tight','holes']:
        print('Running',s,flush=True)
        subprocess.run([sys.executable,s+'.py'],cwd=d,check=True,stdout=subprocess.DEVNULL)
    files='tasks partial trial old gate check_trial check_old regions compact_results tight_results hole_results graph_results'.split()
    for s in files:
        n=s+'.json'
        assert (d/n).read_text()==(root/n).read_text(),n
    def stable(path):
        with open(path) as f:return [{k:v for k,v in row.items() if k not in ('ms','setup','search','verify')} for row in csv.DictReader(f)]
    for s in ('score.csv','gate_score.csv'):assert stable(root/s)==stable(d/s)
    if shutil.which('node'):subprocess.run(['node','test.js'],cwd=d,check=True)
print('PASS. Twelve deterministic results and both work tables reproduced. Timings excluded.')

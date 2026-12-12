from pathlib import Path
import sys,hashlib,tempfile,shutil,subprocess,csv
if not __debug__:raise RuntimeError('Enable assertions.')
p=Path(__file__).resolve().parent
for f in list(p.glob('*.sha256'))+[p/'SHA256SUMS.txt']:
    if f.exists():
        for line in f.read_text().splitlines():
            h,k=line.split('  ',1);assert hashlib.sha256((p/k).read_bytes()).hexdigest()==h,k
with tempfile.TemporaryDirectory() as root:
    d=Path(root)
    for f in p.iterdir():
        if f.suffix in ('.py','.html','.js'):shutil.copyfile(f,d/f.name)
    shutil.copytree(p/'previous',d/'previous',ignore=shutil.ignore_patterns('__pycache__'))
    for k in 'run audit stats shapes local all_support'.split():
        print('Running',k,flush=True)
        subprocess.run([sys.executable,k+'.py'],cwd=d,check=True,stdout=subprocess.DEVNULL)
    for k in 'inputs.json support.json plans.json exact.json partitions.json cases.csv shape.json shape_hits.json local.json'.split():
        assert (d/k).read_text()==(p/k).read_text(),k
    def fixed(f):
        with f.open() as a:return [{k:v for k,v in row.items() if k not in 'ms setup inference other verify analysis_ms'.split()} for row in csv.DictReader(a)]
    assert fixed(p/'score.csv')==fixed(d/'score.csv')
    if shutil.which('node'):subprocess.run(['node','test.js'],cwd=d,check=True)
print('PASS. Nine files and the work totals reproduced. Machine timing excluded.')

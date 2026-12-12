from pathlib import Path
import shutil,sys,hashlib,subprocess,tempfile,csv
if not __debug__:raise RuntimeError('Enable assertions')
p=Path(__file__).resolve().parent
for f in list(p.glob('*.sha256'))+[p/'SHA256SUMS.txt']:
    if f.exists():
        for line in f.read_text().splitlines():
            h,k=line.split('  ',1);assert hashlib.sha256((p/k).read_bytes()).hexdigest()==h,k
with tempfile.TemporaryDirectory() as root:
    d=Path(root)
    for f in p.iterdir():
        if f.suffix in ('.py','.html','.js'):shutil.copyfile(f,d/f.name)
    for k in 'run audit lazy_builder second confirm coefficients verify_more extend stats'.split():
        print(k,flush=True)
        subprocess.run([sys.executable,k+'.py'],cwd=d,check=True,stdout=subprocess.DEVNULL)
    names='inputs.json plans.json exact.json lazy.py lazy_results.json delayed.json confirm_inputs.json confirm_results.json coefficients.json extension.json cache_plans.json capability.csv'.split()
    for k in names:assert (d/k).read_text()==(p/k).read_text(),k
    def compare(f):
        with f.open() as g:return [{k:v for k,v in row.items() if k not in 'ms shared setup search check'.split()} for row in csv.DictReader(g)]
    assert compare(p/'score.csv')==compare(d/'score.csv')
    if shutil.which('node'):subprocess.run(['node','test.js'],cwd=d,check=True)
print('PASS. 12 deterministic files and all work totals reproduced. Timings excluded.')

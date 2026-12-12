from pathlib import Path
import hashlib,shutil,tempfile,subprocess,sys
if not __debug__:raise RuntimeError('Enable assertions')
here=Path(__file__).resolve().parent
for p in list(here.glob('*.sha256'))+[here/'SHA256SUMS.txt']:
    if p.exists():
        for row in p.read_text().splitlines():
            h,f=row.split('  ',1)
            assert hashlib.sha256((here/f).read_bytes()).hexdigest()==h,f
with tempfile.TemporaryDirectory() as tmp:
    dest=Path(tmp)
    for f in here.iterdir():
        if f.suffix in ('.py','.html','.js'):shutil.copyfile(f,dest/f.name)
    shutil.copytree(here/'inherited',dest/'inherited',ignore=shutil.ignore_patterns('__pycache__'))
    for f in ('experiment','audit','diagnostic','summary','control','extra_check','lookup'):
        print(f,flush=True);subprocess.run([sys.executable,f+'.py'],check=True,cwd=dest,stdout=subprocess.DEVNULL)
    for f in ['inputs.json','plans.json','results.csv','audit.json','diagnostic.json','control.json','exception.json','lookup.json']:
        assert (here/f).read_text()==(dest/f).read_text(),f
    import csv
    def work(file):
        with open(file) as q:
            return [{h:x for h,x in row.items() if h not in ['ms','compile','solve','check']} for row in csv.DictReader(q)]
    assert work(here/'aggregates.csv')==work(dest/'aggregates.csv')
    if shutil.which('node'):subprocess.run(['node','test.js'],cwd=dest,check=True)
print('PASS · Eight deterministic files and aggregate work counts reproduced. Timing and console logs excluded.')

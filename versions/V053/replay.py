"""Fresh offline replay. No packages, network or external data. Use Python 3.12."""
import sys,hashlib,json,shutil,subprocess,tempfile
from pathlib import Path
from time import perf_counter
if not __debug__:raise RuntimeError('Enable assertions')
root=Path(__file__).resolve().parent
for manifest in ['PLAN.sha256','FREEZE.sha256','COMPACT_PLAN.sha256','SHA256SUMS.txt']:
    for line in (root/manifest).read_text().splitlines():
        h,p=line.split(maxsplit=1)
        assert hashlib.sha256((root/p).read_bytes()).hexdigest()==h,p
with tempfile.TemporaryDirectory() as tmp:
    d=Path(tmp)
    for p in root.glob('*.py'):shutil.copy(p,d)
    shutil.copy(root/'example.json',d)
    for command,log in [('study.py train',None),('study.py test','testing.log'),('summarize.py','summary.log'),
            ('compact.py','compact.log'),('audit.py','audit.log'),('words.py','words.log'),
            ('explore.py example.json','example_output.json')]:
        t=perf_counter()
        r=subprocess.run([sys.executable,*command.split()],cwd=d,check=True,capture_output=True,text=True)
        if log:
            if log=='summary.log':assert r.stdout.split('test total')[0]==(root/log).read_text().split('test total')[0]
            else:assert r.stdout==(root/log).read_text(),log
        if command=='study.py train':assert (d/'orders.json').read_bytes()==(root/'orders.json').read_bytes()
        print(command,'verified',round(perf_counter()-t,3),'seconds',flush=True)
    for name in ['orders.json','test.json','scores.csv','compact.json','paths.json','words.json']:
        assert (d/name).read_bytes()==(root/name).read_bytes(),name
    from explore import run
    for row in json.loads((d/'test.json').read_text()):
        x={k:[[j for j in range(16) if v>>j&1] for v in A] for k,A in zip('RS',row['V'][1:])}
        assert run(x,'16')['separated']==row['scores']['type'][1]
print('All deterministic data agree. Original timings are preserved.')

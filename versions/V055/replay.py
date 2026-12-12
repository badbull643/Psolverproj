import hashlib,json,shutil,subprocess,sys,tempfile
from pathlib import Path
if not __debug__:raise RuntimeError('Enable assertions')
root=Path(__file__).resolve().parent
for name in ['PLAN.sha256','TRANSFER_PLAN.sha256','TRANSFER_ATTEMPTS.sha256','EXTENSION.sha256','FREEZE.sha256','SHA256SUMS.txt']:
    for line in (root/name).read_text().splitlines():
        h,p=line.split(maxsplit=1)
        assert hashlib.sha256((root/p).read_bytes()).hexdigest()==h,p
with tempfile.TemporaryDirectory() as tmp:
    d=Path(tmp)
    for p in root.glob('*.py'):shutil.copy(p,d)
    for cmd,log in [('study.py train','train.log'),('study.py test','test.log'),('extension.py','extension.log'),('audit.py','audit.log'),('extra.py','extra.log'),('sharp.py','sharp.log'),('explore.py example.json','example_output.json')]:
        r=subprocess.run([sys.executable,*cmd.split()],cwd=d,check=True,capture_output=True,text=True)
        assert r.stdout==(root/log).read_text(),log
        if cmd=='study.py train':
            for n in ['train.json','orders.json','patterns.json']:assert (root/n).read_bytes()==(d/n).read_bytes()
        print('Verified',cmd,flush=True)
    for n in ['test.json','extension.json','patterns_by_task.csv','scores.csv','hybrid.json','example.json']:
        assert (root/n).read_text()==(d/n).read_text(),n
    data=json.loads((d/'example.json').read_text())
    s=(root/'V55_Witness_Lab.html').read_text(encoding='utf8').split('const cases=')[1].split(';')[0]
    assert json.loads(s)==data['positive']+data['negative']
print('All deterministic data match. Timings retained separately.')

"""Recreate all deterministic V54 data in a temporary directory."""
import sys,hashlib,json,shutil,subprocess,tempfile
from pathlib import Path
if not __debug__:raise RuntimeError('Enable assertions')
root=Path(__file__).resolve().parent
for manifest in ['PLAN.sha256','FREEZE.sha256','FOLLOWUP.sha256','MACROS.sha256','SHA256SUMS.txt']:
    for line in (root/manifest).read_text().splitlines():
        h,p=line.split(maxsplit=1)
        assert hashlib.sha256((root/p).read_bytes()).hexdigest()==h,p
with tempfile.TemporaryDirectory() as tmp:
    d=Path(tmp)
    for p in root.glob('*.py'):shutil.copy(p,d)
    shutil.copy(root/'example.json',d)
    for command,log in [('systems.py','training.log'),('study.py dev',None),('study.py test','testing.log'),('summarize.py','summary.log'),
            ('exact.py','exact.log'),('macros.py train',None),('macros.py test','followup.log'),('compact.py','compact.log'),
            ('boundary.py','boundary.log'),('explore.py example.json','example_output.json')]:
        r=subprocess.run([sys.executable,*command.split()],cwd=d,check=True,capture_output=True,text=True)
        if log:
            assert r.stdout.split('train ns')[0]==(root/log).read_text().split('train ns')[0],log
        if command=='systems.py':assert (d/'orders.json').read_bytes()==(root/'orders.json').read_bytes()
        if command=='macros.py train':assert (d/'macros.json').read_bytes()==(root/'macros.json').read_bytes()
        print(command,'verified',flush=True)
    for name in ['orders.json','development.json','test.json','scores.csv','exact.json','macros.json','followup.json','compact.json','boundary.json']:
        assert (d/name).read_bytes()==(root/name).read_bytes(),name
    from explore import run
    from check import unpack,reference
    from systems import bits
    count=0
    for r in json.loads((d/'test.json').read_text()):
        A,B=unpack(r['M'])
        for i in bits(r['hard']):
            v=run(dict(A=A,B=B,pair=reference(r['M'])[i]))
            assert v['minimum_conjunction_height']==1 and v['shortest_distinguishing_word'] is None
            count+=1
    assert count==70
print('Verified all 70 held-out pairs. All deterministic results agree. Original timing samples preserved.')

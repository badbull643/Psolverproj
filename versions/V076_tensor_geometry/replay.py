import sys,hashlib,tempfile,shutil,subprocess
from pathlib import Path
root=Path(__file__).resolve().parent
def verify(name):
    for line in (root/name).read_text().splitlines():
        want,file=line.split('  ',1)
        assert hashlib.sha256((root/file).read_bytes()).hexdigest()==want,file
for f in ('PLAN.sha256','FOLLOWUP.sha256','SHA256SUMS'):verify(f)
with tempfile.TemporaryDirectory() as d:
    p=Path(d)
    shutil.copytree(root/'data',p/'data')
    for file in ['check.py','ask.py','chain.py']:
        subprocess.run([sys.executable,'-B',str(root/file)],cwd=d,check=True)
    for file in ['predictions.csv','questions.csv','tables.json']:
        assert (root/file).read_bytes()==(p/file).read_bytes(),file
print('Checksums, exact decisions and reproduced tables passed.')

from tempfile import TemporaryDirectory
from pathlib import Path
import sys,subprocess,shutil,hashlib
root=Path(__file__).resolve().parent
assert __debug__
if (root/'SHA256SUMS.txt').exists():
    for row in (root/'SHA256SUMS.txt').read_text().splitlines():
        h,s=row.split('  ',1);assert hashlib.sha256((root/s).read_bytes()).hexdigest()==h,s
with TemporaryDirectory() as d:
    base=Path(d)/'copy'
    shutil.copytree(root,base,ignore=shutil.ignore_patterns('__pycache__','*.pyc',Path(d).name))
    files=list(root.glob('*.csv'))+[root/'V65_Trial_Explorer.html']
    for f in files:(base/f.name).unlink()
    for script in ['analyse.py','bill.py','lab.py']:
        subprocess.run([sys.executable,script],cwd=base,check=True,stdout=subprocess.DEVNULL)
    for f in files:assert f.read_bytes()==(base/f.name).read_bytes(),f
    print('Verified independent audit and regenerated',len(files),'tables and viewer files.')

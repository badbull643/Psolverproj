"""Clean replay, timings excluded. Use --addendum to rerun the original separate script."""
import hashlib,json,subprocess,sys,tempfile,shutil,zipfile
from pathlib import Path
here=Path(__file__).resolve().parent
if not __debug__:raise RuntimeError('enable assertions')
def check(folder,file):
    for line in (folder/file).read_text().splitlines():
        h,f=line.split('  ',1)
        if hashlib.sha256((folder/f).read_bytes()).hexdigest()!=h:raise ValueError(f)
for f in list(here.glob('*.sha256'))+[here/'SHA256SUMS.txt']:
    if f.exists() and f.name!="INPUTS.sha256":check(here,f.name)
with tempfile.TemporaryDirectory() as d:
    t=Path(d)
    for f in here.iterdir():
        if f.is_file() and f.suffix in ('.py','.md','.sha256'):shutil.copyfile(f,t/f.name)
    def run(name,*args):
        print(name,flush=True)
        subprocess.run([sys.executable,name+'.py',*args],cwd=t,stdout=subprocess.DEVNULL,check=True)
    for name in ['check_a5','trial','select_a5','analyse','partial','guarantee','scope','rank','strata','boundary']:
        run(name)
    for f in here.glob('*.json'):
        if f.name!='times.json':
            if json.loads((t/f.name).read_text())!=json.loads(f.read_text()):raise ValueError(f.name)
    if (t/'cost.csv').read_text()!=(here/'cost.csv').read_text():raise ValueError('cost.csv')
    if (here/'explorer.py').exists():
        run('explorer')
        if (t/'V68_Explorer.html').read_text()!=(here/'V68_Explorer.html').read_text():raise ValueError('chart')
        if shutil.which('node'):subprocess.run(['node','test_chart.js'],cwd=here,check=True)
    with zipfile.ZipFile(here/'Shape_of_a_Problem_V63_Addendum.zip') as z:z.extractall(t)
    base=t/'Shape_of_a_Problem_V63_Addendum'
    check(base,'SHA256SUMS.txt')
    if '--addendum' in sys.argv:
        run(str(base/'addendum_experiments'),'recheck')
        for f in (base/'outputs').glob('*.csv'):
            if (t/'recheck'/f.name).read_bytes()!=f.read_bytes():raise ValueError(f.name)
        print('PASS. Original seven addendum CSVs.')
print('PASS. V68 deterministic results and archived checksums.')

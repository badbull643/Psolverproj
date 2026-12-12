import json,sys,shutil,subprocess,tempfile,itertools
from pathlib import Path
root=Path.cwd()
def clean(x):
 if isinstance(x,list):return list(map(clean,x))
 if isinstance(x,float):return None
 return x
with tempfile.TemporaryDirectory(dir=root) as d:
 p=Path(d)
 for a in [*root.glob('*.py'),root/'tables.json',*root.glob('original*.jsonl')]:shutil.copy(a,p)
 def run(name,*args):
    with open(p/(name+'.log'),'w') as f:subprocess.run([sys.executable,name+'.py',*args],stdout=f,cwd=p,check=True)
 for name in ['seven','four']:
    run('search',name)
    for a,b in itertools.zip_longest(*[map(json.loads,open(q/(name+'.jsonl'))) for q in [root,p]]):
        assert clean(a)==clean(b)
    print('matched',name,flush=True)
 for name in ['compare','count','family','spectral']:run(name)
 for name in ['family1.json','family2.json']:assert clean(json.load(open(p/name)))==clean(json.load(open(root/name)))
 assert (p/'spectral.log').read_text().splitlines()[:-1]==(root/'spectral.log').read_text().splitlines()[:-1]
 print('matched constructed cases and retrospective counts',flush=True)

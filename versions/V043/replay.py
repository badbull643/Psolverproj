import tempfile,json,itertools,subprocess,shutil,sys
from pathlib import Path
root=Path.cwd()
def clean(x):
 if isinstance(x,float):return None
 if isinstance(x,list):return list(map(clean,x))
 return x
with tempfile.TemporaryDirectory(dir=root) as tmp:
 p=Path(tmp)
 for a in root.glob('*.py'):shutil.copy(a,p)
 for name in ['certify','sharp','raw','stress','sweep','audit']:
    with open(p/(name+'.log'),'w') as f:subprocess.run([sys.executable,name+'.py'],stdout=f,cwd=p,check=True)
    print('ran',name,flush=True)
 for a in sorted([*root.glob('*.json'),*root.glob('*.jsonl')]):
    for x,y in itertools.zip_longest(*[map(json.loads,open(q)) for q in [a,p/a.name]]):
        assert clean(x)==clean(y)
    print('matched',a.name,flush=True)

import sys,shutil,subprocess,tempfile,json
from pathlib import Path
root=Path.cwd()
def clean(x):
 if isinstance(x,float):return None
 if isinstance(x,list):return list(map(clean,x))
 if isinstance(x,dict):return {k:clean(v) for k,v in x.items()}
 return x
with tempfile.TemporaryDirectory(dir=root) as tmp:
 work=Path(tmp)
 for p in root.glob('*.py'):shutil.copy(p,work)
 for task in ['generate','main','stats','boundary','audit','expose','ties']:
    with open(work/(task+'.log'),'w') as f:subprocess.run([sys.executable,task+'.py'],stdout=f,cwd=work,check=True)
    if task in ('boundary','audit'):
        a=task+'.log'
        assert (root/a).read_text().splitlines()[:-1]==(work/a).read_text().splitlines()[:-1]
        print('matched',a,flush=True)
 for name in ['tables.json','results.jsonl','expose.json','ties.json']:
    def read(p):return clean([json.loads(s) for s in p.read_text().splitlines()])
    assert read(root/name)==read(work/name)
    print('matched',name,flush=True)

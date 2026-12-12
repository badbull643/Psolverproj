import json,subprocess,sys,tempfile,shutil,os
from pathlib import Path
root=Path.cwd()
def clean(x):
 if isinstance(x,float):return 0
 if isinstance(x,list):return list(map(clean,x))
 if isinstance(x,dict):return {k:clean(v) for k,v in x.items()}
 return x
with tempfile.TemporaryDirectory(dir=root) as tmp:
 for x in [*root.glob('*.py'),root/'inputs.json',root/'transfer.json']:shutil.copy(x,tmp)
 for name in ['cases','trial','corrected','stats','exact','audit','baseline']:
    with open(Path(tmp)/(name+'.log'),'w') as f:subprocess.run([sys.executable,name+'.py'],cwd=tmp,stdout=f,check=True)
 for p in ['cases.json','raw.jsonl','final.jsonl','audit.json','baseline.json']:
    def read(x):return clean(list(map(json.loads,x.read_text().splitlines())))
    assert read(root/p)==read(Path(tmp)/p)
    print('matched',p)
 assert (root/'exact.log').read_text().splitlines()[:2]==(Path(tmp)/'exact.log').read_text().splitlines()[:2]
 print('matched exact counts')

import tempfile,shutil,sys,subprocess,ast
from pathlib import Path
root=Path.cwd()
with tempfile.TemporaryDirectory(dir=root) as tmp:
 p=Path(tmp)
 for a in [*root.glob('*.py'),*root.glob('*.jsonl'),root/'collide.log']:shutil.copy(a,p)
 for name in ['profiles','bounds','witness','independent','tail','tight','budget']:
    with open(p/(name+'.log'),'w') as f:subprocess.run([sys.executable,name+'.py'],cwd=p,stdout=f,check=True)
    print('ran',name,flush=True)
 for ext in ['*.metrics','*.checks','*.json']:
    for a in sorted(root.glob(ext)):
        assert a.read_bytes()==(p/a.name).read_bytes()
        print('matched',a.name,flush=True)
 def rows(a):return [ast.literal_eval(l)[:6] for l in a.read_text().splitlines() if l.startswith('[')]
 assert rows(root/'budget.log')==rows(p/'budget.log')
 print('matched budget results')

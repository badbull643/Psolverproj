import sys,os,json,shutil,tempfile,subprocess,ast
from pathlib import Path
root=Path.cwd()
with tempfile.TemporaryDirectory(dir=root) as d:
 p=Path(d)
 for a in root.glob('*.py'):shutil.copy(a,p)
 for s in ['cube','symbolic','pointer','rates','fast']:
    with open(p/(s+'.log'),'w') as f:subprocess.run([sys.executable,s+'.py'],cwd=p,stdout=f,env=dict(os.environ,OPENBLAS_NUM_THREADS='1'),check=True)
    print('ran',s,flush=True)
 for a in [*root.glob('plan*.json'),root/'symbolic.json',root/'pointer.json',root/'tradeoffs.csv']:
    assert a.read_bytes()==(p/a.name).read_bytes()
 def stats(a):return [ast.literal_eval(x)[:6] for x in a.read_text().splitlines() if x.startswith('[')]
 assert stats(root/'fast4.log')==stats(p/'fast.log')
 print('matched all schedules, summary tables and budget-search outcomes and counts')

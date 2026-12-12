from pathlib import Path
import tempfile,subprocess,sys,shutil
base=Path.cwd()
with tempfile.TemporaryDirectory(dir=base) as d:
 p=Path(d)
 for a in [*base.glob('*.py'),*base.glob('*.jsonl'),*base.glob('witness*.json')]:shutil.copy(a,p)
 for name in ['menu','inspect_pair','probe','small','compile2','compare','experiment']:
    with open(p/(name+'.log'),'w') as f:subprocess.run([sys.executable,name+'.py'],cwd=p,stdout=f,check=True)
    print('ran',name,flush=True)
 for a in [*base.glob('*.metrics'),*base.glob('probe*.json'),*base.glob('compare*.json'),base/'compiled.json',base/'inspect_pair.log',base/'menu.log']:
    assert a.read_bytes()==(p/a.name).read_bytes()
    print('matched',a.name,flush=True)

import difflib,shutil,subprocess,sys
from pathlib import Path
sys.path.insert(0,'v212_self_application/engineering')
import candidate_readiness as cr
new=Path('v212_self_application/strict_source/psolve')
for tag,base in [('CP54',Path('cp54-control/stage/source/psolve')),('CP63',Path('cp64-cp63/stage/source/psolve'))]:
 names=sorted(set(x.name for x in base.glob('*.py'))|set(x.name for x in new.glob('*.py')))
 chunks=[]
 for name in names:
    x=base/name;y=new/name;sub='v212_self_application/strict_source/psolve/'+name
    a=x.read_text().splitlines(keepends=True) if x.exists() else []
    b=y.read_text().splitlines(keepends=True) if y.exists() else []
    chunks.extend(difflib.unified_diff(a,b,'a/'+sub if x.exists() else '/dev/null','b/'+sub if y.exists() else '/dev/null'))
 p=Path(f'cp65_delivery/{tag}_to_CP65.patch');p.write_text(''.join(chunks))
 target=Path(f'cp65_delivery/check-{tag}')/'v212_self_application/strict_source'
 target.mkdir(parents=True,exist_ok=False);(target/'psolve').mkdir()
 for f in base.glob('*.py'):shutil.copy(f,target/'psolve'/f.name)
 cwd=target.parents[1]
 subprocess.run(['git','apply','--check',str(p.resolve())],cwd=cwd,check=True)
 subprocess.run(['git','apply',str(p.resolve())],cwd=cwd,check=True)
 assert cr.source_inventory(target)==cr.source_inventory(new.parent)
 print(p, 'checked exact CP65 inventory',flush=True)
 shutil.rmtree(cwd)

from pathlib import Path
import shutil
root=Path(__file__).resolve().parent
# In Git the V188 delta is layered over V187; initialize that ancestor first.
base=root.parent/'v188_development'
for src in (root.parent/'v187_development',base):
 for kind in ('psolve','tests'):
  for p in (src/kind).rglob('*'):
   if p.is_file() and '__pycache__' not in p.parts:
    dst=root/kind/p.relative_to(src/kind)
    if not dst.exists():dst.parent.mkdir(parents=True,exist_ok=True);shutil.copy2(p,dst)
for src,dst in [(base/'control/v187_templates.json',root/'control/v187_templates.json'),(root.parent/'v187_development/audit/score_v185.py',root/'audit/score_v185.py')]:
 if not dst.exists():dst.parent.mkdir(parents=True,exist_ok=True);shutil.copy2(src,dst)

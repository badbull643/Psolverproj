from pathlib import Path
import shutil
root=Path(__file__).resolve().parent
for version in ('v187_development','v188_development','v189_development','v190_development','v191_development'):
 base=root.parent/version
 for kind in ('psolve','tests'):
  for p in (base/kind).rglob('*'):
   if p.is_file() and '__pycache__' not in p.parts:
    dst=root/kind/p.relative_to(base/kind)
    if not dst.exists():dst.parent.mkdir(parents=True,exist_ok=True);shutil.copy2(p,dst)
base=root.parent/'v191_development'
for p in (base/'cases').rglob('*'):
 if p.is_file():
  dst=root/'cases'/p.relative_to(base/'cases')
  if not dst.exists():dst.parent.mkdir(parents=True,exist_ok=True);shutil.copy2(p,dst)
for src,dst in [(base/'control/v187_templates.json',root/'control/v187_templates.json'),(root.parent/'v187_development/audit/score_v185.py',root/'audit/score_v185.py')]:
 if not dst.exists():dst.parent.mkdir(parents=True,exist_ok=True);shutil.copy2(src,dst)

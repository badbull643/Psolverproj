"""Populate unchanged base modules/tests from the V187 ancestor.
Only missing files are copied; V188 delta is versioned in this folder.
"""
from pathlib import Path
import shutil
root=Path(__file__).resolve().parent;base=root.parent/'v187_development'
for kind in ('psolve','tests'):
 for p in (base/kind).rglob('*'):
  if p.is_file() and '__pycache__' not in p.parts:
   q=root/kind/p.relative_to(base/kind)
   if not q.exists():q.parent.mkdir(parents=True,exist_ok=True);shutil.copy2(p,q)
for src,dst in [(base/'templates.json',root/'control/v187_templates.json'),(base/'audit/score_v185.py',root/'audit/score_v185.py')]:
 if not dst.exists():dst.parent.mkdir(parents=True,exist_ok=True);shutil.copy2(src,dst)

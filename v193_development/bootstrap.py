from pathlib import Path
import shutil
root=Path(__file__).resolve().parent
parent=root.parent/'v192_development'
for kind in ('psolve','tests','cases'):
 for p in (parent/kind).rglob('*'):
  if p.is_file() and '__pycache__' not in p.parts:
   dst=root/kind/p.relative_to(parent/kind)
   if not dst.exists():dst.parent.mkdir(parents=True,exist_ok=True);shutil.copy2(p,dst)

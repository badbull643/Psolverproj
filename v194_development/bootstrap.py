from pathlib import Path
import shutil
root=Path(__file__).resolve().parent
parent=root.parent/'v193_development'
for kind in ('psolve','tests','cases','control'):
    for p in (parent/kind).rglob('*'):
        if p.is_file() and '__pycache__' not in p.parts:
            dst=root/kind/p.relative_to(parent/kind)
            if not dst.exists():dst.parent.mkdir(parents=True,exist_ok=True);shutil.copy2(p,dst)
if not (root/'v193_library.json').exists():shutil.copy2(parent/'library.json',root/'v193_library.json')

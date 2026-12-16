"""Build a reviewable diagnostic/custody image from trusted Debian-style
system Python. This is not an attestation. The independent custodian must
inspect the tree, dependencies and hash before use. No network install.
"""
import argparse,os,re,shutil,subprocess
from pathlib import Path
import candidate_readiness as CR

def build(root):
    python=Path('/usr/bin/python3')
    stdlib=Path(subprocess.check_output([str(python),'-I','-B','-S','-c','import sysconfig;print(sysconfig.get_path("stdlib"))'],text=True).strip())
    if not stdlib.is_absolute() or not str(stdlib).startswith('/usr/lib/python') or not stdlib.is_dir():raise ValueError('Debian-style trusted stdlib path required')
    root.mkdir(parents=True,exist_ok=False)
    for name in CR.MOUNT_DIRS:(root/name).mkdir()
    for name in ('input.json','config.json'):(root/'mission'/name).touch()
    def copy(src):
        src=Path(src)
        if not src.is_absolute() or not str(src).startswith(('/usr/','/lib/','/lib64/')) or not src.is_file():raise ValueError('non-system dependency')
        dest=root/str(src).lstrip('/')
        if dest.exists():return
        dest.parent.mkdir(parents=True,exist_ok=True)
        shutil.copy2(src,dest,follow_symlinks=True)
    copy(python)
    def ignore(directory,names):
        return {x for x in names if x in ('site-packages','dist-packages','__pycache__','test','tests','idlelib','tkinter','ensurepip','venv') or x.endswith(('.pyc','.pyo'))}
    shutil.copytree(stdlib,root/str(stdlib).lstrip('/'),ignore=ignore,symlinks=False)
    objects=[python]+[p for p in stdlib.rglob('*.so') if (root/str(p).lstrip('/')).is_file()]
    # Locate system dynamic libraries of the reviewed interpreter and its
    # installed standard-library extensions. ldd only on trusted host
    # system binaries, never on candidate code or mission data.
    for obj in objects:
        r=subprocess.run(['ldd',str(obj)],capture_output=True,text=True,check=True,env={'PATH':'/usr/bin:/bin','LC_ALL':'C'})
        if 'not found' in r.stdout:raise ValueError('missing dynamic dependency '+str(obj))
        for line in r.stdout.splitlines():
            hit=re.search(r'(?:=>\s+|^\s*)(/[^\s]+)\s+\(',line)
            if hit:copy(hit.group(1))
    return CR.runtime_identity(root)

def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('root',type=Path);p.add_argument('inventory',type=Path);a=p.parse_args()
    if a.inventory.exists():raise ValueError('fresh inventory required')
    info=build(a.root);CR.save(a.inventory,info);print(info['sha256'])
if __name__=='__main__':main()

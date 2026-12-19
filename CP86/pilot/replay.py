import subprocess,sys,tempfile
from pathlib import Path
root=Path(__file__).resolve().parent
def run(folder,*args):
    return subprocess.check_output([sys.executable,*args],cwd=root/folder)
run('CP86','-m','unittest')
with tempfile.TemporaryDirectory() as d:
    for folder,script,record in [('CP86','run.py','evidence.jsonl'),
                                 ('CP87','run.py','evidence.jsonl'),
                                 ('CP87','diagnostic.py','diagnostic.txt')]:
        data=run(folder,script)
        if data!=(root/folder/record).read_bytes(): raise ValueError(script)
        if folder=='CP87' and script=='run.py':
            path=Path(d)/record
            path.write_bytes(data)
            if run(folder,'check.py',str(path))!=(root/folder/'summary.txt').read_bytes():
                raise ValueError('summary')
        print(folder,script,'matched',flush=True)

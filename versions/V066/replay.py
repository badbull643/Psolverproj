"""Regenerate the experiments in isolation and compare non-timing results."""
import csv, hashlib, shutil, subprocess, sys, tempfile
from pathlib import Path
here = Path(__file__).resolve().parent
if not __debug__: raise RuntimeError("Run without -O")
for label in ('FREEZE.sha256','STRESS.sha256','SHA256SUMS.txt'):
    if label=='SHA256SUMS.txt' and not (here/label).exists():continue
    for line in (here/label).read_text().splitlines():
        digest, name = line.split('  ',1)
        if hashlib.sha256((here/name).read_bytes()).hexdigest()!=digest:raise ValueError(name)
def stable(p):
    with p.open(newline='') as f:
        return [{k:v for k,v in r.items() if not k.endswith('_ns')} for r in csv.DictReader(f)]
with tempfile.TemporaryDirectory() as directory:
    tmp=Path(directory)
    for src in here.iterdir():
        if src.is_file() and src.suffix in {'.py','.sha256','.md'}:shutil.copyfile(src,tmp/src.name)
    for script in ('theory_test','run','audit','summary','stress'):
        print('Checking',script,flush=True)
        with (tmp/('theory.json' if script=='theory_test' else script+'.log')).open('wb') as log:
            subprocess.run([sys.executable,script+'.py'],cwd=tmp,check=True,stdout=log)
    for name in ('raw.json','theory.json'):
        if (tmp/name).read_bytes()!=(here/name).read_bytes():raise ValueError(name)
    for name in ('steps','totals','prefix','crossover','transfer','transfer_matrix','stress'):
        if stable(tmp/(name+'.csv'))!=stable(here/(name+'.csv')):raise ValueError(name)
print('PASS. Both freezes, all primary traces, theory and seven result tables agree. Timings excluded.')

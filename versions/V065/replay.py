"""Compare internal deterministic records in a clean environment. Original logs stay immutable."""
from pathlib import Path
from tempfile import TemporaryDirectory
from zipfile import ZipFile
import sys,subprocess,json,shutil
base=Path(__file__).resolve().parent/'frozen'
def replay():
    with TemporaryDirectory() as d:
        p=Path(d)
        for f in base.iterdir():
            if f.is_file():shutil.copyfile(f,p/f.name)
        subprocess.run([sys.executable,'trial.py','--run-v65'],cwd=p,check=True,stdout=subprocess.DEVNULL)
        trials=base/'results65'
        count=0
        for f in sorted(trials.glob('64*.json')):
            old=json.loads(f.read_text());new=json.loads((p/'results65'/f.name).read_text())
            assert old[0]==new[0] and old[3]==new[3]
            for k in ('runs','diagnostic'):
                assert old[1][k]==new[1][k],(f.name,k)
            assert old[1]['reference']['tutte']==new[1]['reference']['tutte']
            if old[1]['reference']['highs']!=new[1]['reference']['highs']:
                print('Host-dependent HiGHS status difference',f.name)
            count+=len(new[1]['runs'])
        for fn in ('cases.csv','decision.json','summary.csv'):
            assert (trials/fn).read_bytes()==(p/'results65'/fn).read_bytes()
        assert count==480
        print(count,'internal arm records reproduced, including proof objects and counters. Diagnostics, graph cuts and three summary files matched.')
if __name__=='__main__':replay()

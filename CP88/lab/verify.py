"""Run from this directory with Python 3.12. Does not modify the evidence."""
import json,subprocess,sys
from pathlib import Path
from collections import defaultdict
from lab import audit
from copy import deepcopy
from study import cases


def check(ok):
    if not ok:
        raise ValueError('mismatch')


def must_reject(c,r):
    try:
        audit(c,r)
    except ValueError:
        return
    raise AssertionError('false certificate accepted')


for script,file in [('study.py','records.jsonl'),('requests.py','requests.jsonl')]:
    data=Path(file).read_bytes()
    check(subprocess.check_output([sys.executable,script])==data)
    counts=defaultdict(lambda:[0,0,0])
    for n,c,arms in map(json.loads,data.splitlines()):
        for mode,r in arms.items():
            check(0<=r['expansions']<=64)
            if r['steps'] is not None:
                audit(c,r)
            v=counts[n,mode]
            v[0]+=int(r['steps'] is not None)
            v[1]+=r['expansions']
            v[2]+=r['attempts']
    print(file,'reproduced. Each row gives proofs, expansions, attempted matches.')
    for k,v in counts.items():
        if k[0] in ['independent','mixed','detour','coupled']:
            print(*k,*v)

n,c,arms=json.loads(Path('records.jsonl').read_text().splitlines()[0])
good=arms['guided']
check(good['witness']=={'?z':['*','x','y']})
bad=deepcopy(good)
bad['witness']['?z']='x'
must_reject(c,bad)
bad=deepcopy(good)
bad['steps'][1][3][-1]='invented'
must_reject(c,bad)
bad=deepcopy(good)
bad['steps'][1][2]=[1]
must_reject(c,bad)
must_reject(dict(cases())['incompatible'],{'steps':[],'witness':{'?z':'a'}})
print('Four corrupted or invalid derivations rejected.')

"""After scoring only. Resolve a solver status independently, never alter a score."""
from pathlib import Path
from time import perf_counter_ns
import json,gzip
from frozen.engine import solve
from frozen.verify import check
root=Path(__file__).resolve().parent
i,run,_,_=json.loads((root/'frozen/results65/640117.json').read_text())
assert all(x[0]['answer']=='cap' for x in run['runs'].values())
n,A=i[-1]
p,c,t=solve(n,A,'mrv',500000)
assert p[0]=='no'
t0=perf_counter_ns()
bill=check(n,A,p)
dt=perf_counter_ns()-t0
data=json.dumps([i[3],p,c,bill],separators=(',',':')).encode()
f=root/'posthoc_640117.json.gz'
if f.exists():assert gzip.decompress(f.read_bytes())==data
else:f.write_bytes(gzip.compress(data,mtime=0))
print(i[3],p[0],c,'verify work',bill,'elapsed ns',t,dt,'proof record bytes',len(data))

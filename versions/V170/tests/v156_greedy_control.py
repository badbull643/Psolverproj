"""Supplemental seed-matched generic restart control (not primary run)."""
import json,time
from psolve import reasoning as R,resumable_optimization as O
from v156_stress import ROOT,F,literal_witness,save
if __name__=='__main__':
    cert=json.loads((ROOT/'projection_certificate_4.json').read_text())
    g=R.decode(cert['ground']);edges=[r['mask'] for r in cert['conflicts']]
    rows=[]
    for k in (32,256):
        t=time.monotonic();s=O.MaximumSession(len(g),edges,k,F['seed'])
        w=frozenset(v for i,v in enumerate(g) if s.best>>i&1);assert literal_witness(4,w)
        rows.append(dict(restarts=k,lower=len(w),initial_upper=s.snapshot()['upper'],witness=R.encode(w),wall_seconds=time.monotonic()-t))
        print(k,len(w),flush=True)
    save('supplemental_greedy_4',rows)

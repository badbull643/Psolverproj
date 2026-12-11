"""Run frozen offline benchmark, standard library only."""
from pathlib import Path
from math import comb
import json,time,hashlib
from engine import Engine,dictionary,structural,verify,apply
from lazy import solve
ROOT=Path(__file__).parent

def full(t,cap,order):
    now=time.perf_counter_ns();st=Engine(t)
    if order=='structural':
        bonus=structural(t);first=sorted(bonus,key=lambda m:(-bonus[m],m.bit_count(),m))
        def seq():
            yield from first
            yield from (m for m in dictionary(t) if m not in bonus)
    else:
        def seq():yield from dictionary(t)
    status='no-separator-in-dictionary'
    for m in seq():
        if st.columns>=cap:status='column-cap';break
        st.add(m,detail=False)
        if st.certificate:status='separated';break
    return dict(status=status,certificate=st.certificate,wall_ns=time.perf_counter_ns()-now,work=st.work())

def run():
    raw=(ROOT/'protocol.json').read_bytes();assert hashlib.sha256(raw).hexdigest()==(ROOT/'PROTOCOL.sha256').read_text().split()[0]
    p=json.loads(raw);old=json.loads((ROOT/'v5_protocol.json').read_text());refs=json.loads((ROOT/'references.json').read_text())+json.loads((ROOT/'v5_references.json').read_text());refs={r['task']:r for r in refs};results=[]
    for t in old['tasks']+p['tasks']:
        ref=refs[t['id']];assert verify(t,ref['planted_invariant'],ref['kind']=='separated')
        if ref['path'] is not None:
            x=t['start']
            for j in ref['path']:x=apply(t,x,j)
            assert x==t['target']
        rec=dict(task=t['id'],n=t['n'],dictionary_size=sum(comb(t['n'],k) for k in range(1,t['degree']+1)),truth=ref['kind'],methods={})
        for policy in ('small-row','first-row'):
            r=solve(t,p['support_bound'],p['node_cap'],p['work_cap'],policy=policy);rec['methods'][policy]=r
        for policy in ('degree','structural'):rec['methods'][policy]=full(t,p['full_column_cap'],policy)
        for method,r in rec['methods'].items():
            if r['status']=='separated':assert ref['kind']=='separated' and verify(t,r['certificate'])
            if ref['kind']=='separated':assert r['status']!='excluded-within-bound'
        results.append(rec);print(rec['task'],[(m,r['status'],r['work'].get('columns',0),round(r['wall_ns']/1e6,2)) for m,r in rec['methods'].items()],flush=True)
    (ROOT/'results.json').write_text(json.dumps(results,indent=2)+'\n')
if __name__=='__main__':run()

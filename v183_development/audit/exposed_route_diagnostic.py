"""Post-primary, exposed V182 witness-route diagnostic; no primary credit.
The representation is supplied retrospectively; only separator work paid.
"""
import json,time
from pathlib import Path
from psolve import joint_search as J,interface_search as I,growth as G
from v180_replay import read,value,term
ROOT=Path(__file__).resolve().parents[1]
out=[]
for case in ('05','10'):
    task=read(ROOT.parent/'v182_development'/'cases'/f'{case}.json')
    old=read(ROOT.parent/'v182_development'/'results'/'v180-witness'/case/'answer.json')
    f=tuple(G.decode_data(e) for e in old['certificate']['features'])
    _,types,rows,obs=I.problem(task)
    ft=tuple(G.infer(e,types,{}) for e in f)
    facts,groups=I.partition(I.columns_of(f,rows),obs)
    cur=J.Cursor(ft,groups,30000,5);m=I.Meter(30000,time.monotonic()+6)
    cur.step(m,30000)
    cert=I.make_cert(task,types,rows,obs,f,cur.hit) if cur.hit else None
    if cert:
        vals=[value(cert['expansion'],r) for r in rows];a,b,c=obs
        assert all(not x or y for x,y in zip(a,vals)) and all(not(y or z) or w for y,z,w in zip(vals,b,c))
        assert any(y and not x for x,y in zip(a,vals)) and any(w and not y for w,y in zip(c,vals))
    res=dict(case=case,features=f,witness_total=old['paid'],witness_separator_attempts=old['separator_attempts'],
        status='certified_cut' if cert else 'unresolved',paid=m.paid,loss=cur.loss,certificate=cert,verification=I.verify(task,cert) if cert else None)
    out.append(res);print(case,res['status'],m.paid,cur.loss,flush=True)
(ROOT/'exposed_route_diagnostic.json').write_text(json.dumps(out,indent=1)+'\n')

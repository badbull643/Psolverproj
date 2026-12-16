"""Independent development-only replay of all recovered product/fibre-only
source proof shapes. Uses only V206 lean source and supplied V207 prototype.
Actual old product structure and leaf modes inform the supervised proposal.
These are exposed source replays, not a benchmark or acquired inference.
"""
import json,time,sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT))
from psolve import base_objects as O,base_engine as B,residual_unified as U
from prototype import compact_product as C
def main():
    rows=[]
    for p in sorted((ROOT/'diagnostics/recovered').glob('*.json')):
        r=json.loads(p.read_text());body=r['original_program'].get('body',{})
        if body.get('op')!='product':continue
        children=body['children']
        if not all(type(k)is dict and set(k)=={'mass','total'} and k['mass']['op']==k['total']['op']=='fibre' for k in children):
            row=dict(origin=r['provenance']['origin'],checked=False,attempted=False,reason='outside current product-of-univariate-mass-and-total translation slice; retain for future component generalization')
            rows.append(row);print(row,flush=True);continue
        row=dict(origin=r['provenance']['origin'],attempted=True)
        try:
            m=U.Meter(300000,time.monotonic()+10);a=O.Arena(m);t=B.mission_task(a,r['source_task'])
            w=C.certificate(a,t,m,['progression']*len(children));wire=a.pack(w)
            m2=U.Meter(300000,time.monotonic()+10);b=O.Arena(m2);task=B.mission_task(b,r['source_task']);proof=b.unpack(wire)
            v=C.check(b,task,proof,m2)
            assert v==r['provenance']['answer']
            row.update(answer=v,checked=True,construction_paid=m.paid,replay_paid=m2.paid,replay_work=dict(m2.count),certificate=wire,limitations='supervised fibre witness mode from archive; standalone prototype, not acquisition or a primary run')
        except Exception as e:row.update(checked=False,error=type(e).__name__+': '+str(e))
        rows.append(row)
        print({k:v for k,v in row.items() if k not in ('certificate','replay_work')},flush=True)
        (ROOT/'diagnostics'/('prototype_'+p.stem+'.json')).write_text(json.dumps(row,indent=1,sort_keys=True)+'\n')
        if p.stem=='v191_fresh_10':(ROOT/'diagnostics'/'prototype_result.json').write_text(json.dumps(row,indent=1,sort_keys=True)+'\n')
    (ROOT/'diagnostics'/'prototype_summary.json').write_text(json.dumps([{k:v for k,v in row.items() if k not in ('certificate','replay_work')} for row in rows],indent=1,sort_keys=True)+'\n')
    if not all(x['checked'] for x in rows if x['attempted']):raise SystemExit('some attempted source proof translations failed')
if __name__=='__main__':main()

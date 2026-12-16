"""Checked acquisition; only exposed V191/09, no fresh input seen."""
from pathlib import Path
import time
from psolve import ordered_engine as S,ordered_polynomial as G,base_objects as O,base_engine as B,mission_engine as E,mission as M,residual_unified as U
ROOT=Path(__file__).resolve().parents[1]
def main():
    d=E.read(ROOT/'cases/v191_fresh/09.json')
    r=E.read(ROOT/'diagnostics_v202/v191_fresh_09.json')
    assert r['verified'] and S.verify(d,r['certificate'],300000,time.monotonic()+20)[0]==r['answer']
    learned=[]
    for row in r['discovered']:
        m=U.Meter(300000,time.monotonic()+20);a=O.Arena(m);w=a.unpack(row['proof']);t,b=O.need(w,'proof',2);root,p=O.need(t,'task/nonnegative',2)
        assert M.digest(B.mission(a,root))==M.digest(d)==row['origin_task']
        assert a.value(S.Checker(a,m).check(t,w))==r['answer']
        terms=a.value(O.need(b,'proof/ordered-identity',1)[0]);footprint=tuple(sorted({v['kind'] for v in terms})) or ('square',)
        assert row['name']==G.plan_name(footprint) and tuple(row['plan'])==footprint
        learned.append(dict(name=row['name'],plan=row['plan'],origin_task=row['origin_task'],acquisition_paid=r['total_paid'],acquisition_replay_paid=m.paid,source='diagnostics_v202/v191_fresh_09.json'))
    assert learned
    E.dump(ROOT/'ordered_library.json',learned)
if __name__=='__main__':main()

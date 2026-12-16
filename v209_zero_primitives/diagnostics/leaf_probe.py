"""Independent toy subtask probes of all five host-free leaf definitions.
Not mission solves, not training, no answer/reference accessible to workers.
Each uses the unchanged acquired rule and original or strict checker.
"""
import json,sys
from pathlib import Path
from psolve import lean_engine as L,base_engine as B,mission as M
R=Path(__file__).resolve().parents[1]
rows=json.loads((R/'catalogue.json').read_text())
def build(en,kind):
    a=en.a
    def term(s,free=()):return a.term(M.decode_term(s,{},free))
    c=lambda v:a.call('term/const',a.datum(v))
    x=a.call('term/index',a.call('term/var',a.atom('_compact')),c(0))
    if kind=='semantic-scalar':return B.req(a,'semantic',term('2+3'),a.datum({}))
    if kind=='ring-equality':return B.req(a,'equal',term('x+x',('x',)),term('2*x',('x',)),a.datum(('x',)))
    if kind=='square-leading':return B.req(a,'square-leading',term('x*x',('x',)),a.datum(('x',)))
    if kind=='compact-table':return B.req(a,'compact-table',a.datum(((1,3),)),a.datum((0,)),x,a.atom(True))
    if kind=='compact-fibre':
        g=a.call('term/eq',a.call('term/mod',x,c(2)),c(0))
        return B.req(a,'compact-component',a.datum(((1,10),)),a.datum((0,)),a.seq(g),a.seq(x))
    raise AssertionError(kind)
out=[]
for kind in ('semantic-scalar','ring-equality','square-leading','compact-table','compact-fibre'):
    en=L.Engine(300000,6,rows);t=build(en,kind)
    assert not en.dispatch.primitives
    rec=dict(probe=kind,task=t.op,host_registry_size=len(en.dispatch.primitives))
    try:
        v,w=en.solve(t);rec.update(accepted=True,value=en.a.value(v),proof=w.args[1].op,certificate=en.a.pack(w))
    except B.REJECT as e:rec.update(accepted=False,reason=str(e))
    rec.update(paid=en.m.paid,work=dict(en.m.count),dispatch=dict(en.dispatch_stats),checker_denials=getattr(en.checker,'denied',None))
    out.append(rec)
assert len(out)==5
Path(sys.argv[1]).write_text(json.dumps(out,indent=1,sort_keys=True,default=str)+'\n')
print([(r['probe'],r['accepted'],r.get('value'),r['checker_denials']) for r in out])

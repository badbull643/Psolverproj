"""Exposed development mechanics only. No primary task or result."""
import json,os,subprocess,sys,tempfile,time
from pathlib import Path
from psolve import base_objects as O,proof_rules as Q,syntax_growth as G,acquisition as L,programs as P,elementary as E
from psolve.residual_unified import Meter
from psolve.program_kernel import Invalid
from fractions import Fraction
root=Path(__file__).resolve().parents[1]
results={}
def check(n,v):
    results[n]=bool(v)
    if not v:raise AssertionError(n)
def run():
    m=Meter(5000000,time.monotonic()+100);a=O.Arena(m)
    def eq(n):return a.call('term/eq',Q.const(a,n),Q.const(a,n))
    true=Q.const(a,True);leaf=Q.proof(a,true,'truth',(),())
    def proof(n):return Q.proof(a,eq(n),'elementary-replace',(a.datum(()),true),(leaf,))
    # Exposed mechanics: actual grammar advances beyond cost one without
    # evaluating a candidate. This is deliberately not a discovery task.
    g=G.Growth(a,m,eq(2),3,30000)
    seed=len(g.pool);check('initial_only_literals',g.stats()[1:]==(0,0,0))
    g.get(seed+4*seed*seed);check('growth_reaches_second_layer',g.stats()[2]>0)
    restored=G.Growth.restore(a,m,eq(2),3,30000,g.snapshot())
    check('grammar_cursor_resume',restored.next() is g.next())
    lib=L.Library(a,m,64);check('initial_library_empty',not lib.entries)
    for n in (2,3):
        p=proof(n);Q.replay(a,m,eq(n),p); lib.observe(p)
    check('derived_template_named',len(lib.entries)==1)
    proposals=list(lib.proposals(eq(4)))
    check('acquired_concrete_binding',len(proposals)==1 and proposals[0][1] is proof(4))
    check('composed_register_replay',P.checked(a,m,proposals[0][1])==2)
    check('typed_shared_hole_rejects_foreign_binding',not list(lib.proposals(a.call('term/eq',Q.const(a,4),Q.const(a,5)))))
    try:E.step('mod',(3,2),m)
    except Invalid:check('denied_math_helper',True)
    else:check('denied_math_helper',False)
    check('exact_arithmetic',E.step('div',(1,3),m)==Fraction(1,3))
    with tempfile.TemporaryDirectory(dir=root/'dev') as td:
        td=Path(td); cfg=root/'dev'/'config.json'
        mission={'schema':'psolver-v185','kind':'evaluate','parameters':{},'term':'exists(x,integers(0,10),x==1+1+1)'}
        data=td/'input.json'; data.write_text(json.dumps(mission))
        def worker(directory,args=()):
            r=subprocess.run([sys.executable,'-B','-m','psolve.worker','--input',str(data),'--config',str(cfg),'--directory',str(td/directory),*args],capture_output=True,text=True)
            if r.returncode!=0:raise RuntimeError(r.stderr)
            return json.loads((td/directory/'result.json').read_text())
        cold=worker('cold');paused=worker('sliced',('--slice-expansions','100'));hot=worker('sliced',('--resume',))
        check('exposed_composed_witness_proof_replayed',cold['status']=='certified_claim' and cold['verified'])
        check('actual_grammar_grew',cold['search']['grammar_layers'][2]>0)
        check('pause_not_certified',paused['status']=='paused' and not paused['verified'])
        check('exact_resume',all(cold[k]==hot[k] for k in ('certificate','counts','paid','search','replay_paid')))
        check('exact_event_log',(td/'cold/events.jsonl').read_bytes()==(td/'sliced/events.jsonl').read_bytes())
        check('empty_start',json.loads((td/'cold/events.jsonl').read_text().splitlines()[0])['event']['derived_library_size']==0)
        results['exposed_metrics']={k:cold[k] for k in ('paid','replay_paid','search')}
if __name__=='__main__':
    try:run()
    finally:print(json.dumps(results,indent=2,sort_keys=True))

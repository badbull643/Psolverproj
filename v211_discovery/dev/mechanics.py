"""Exposed engineering probes ONLY; never primary research evidence."""
import json,os,subprocess,sys,tempfile,time
from pathlib import Path
from fractions import Fraction
from psolve import elementary as E,base_objects as O,proof_rules as Q
from psolve.program_kernel import Invalid
from psolve.residual_unified import Meter
root=Path(__file__).resolve().parents[1]
results={}
def check(label,condition):
    results[label]=bool(condition)
    if not condition:raise AssertionError(label)
def rejects(fn):
    try:fn()
    except Invalid:return True
    return False
def run():
    m=Meter(1000000,time.monotonic()+60);a=O.Arena(m)
    check('exact_rational',E.step('div',(1,3),m)==Fraction(1,3))
    check('arithmetic',E.step('add',(1,2),m)==3)
    check('denied_ops',all(rejects(lambda:E.step(op,(2,2),m)) for op in ('pow','mod','floordiv','card','count','total','maximum','minimum','forall','exists','abs')))
    check('boolean_numeric_separation',rejects(lambda:E.step('add',(True,1),m)))
    check('zero_division_rejected',rejects(lambda:E.step('div',(1,0),m)))
    t=Q.const(a,True);f=Q.const(a,False);g=a.call('term/eq',Q.const(a,1),Q.const(a,1))
    proof=Q.proof(a,t,'truth',(),())
    check('truth_accepts',Q.replay(a,m,t,proof))
    check('foreign_goal_rejected',rejects(lambda:Q.replay(a,m,f,proof)))
    check('forged_truth_rejected',rejects(lambda:Q.replay(a,m,f,Q.proof(a,f,'truth',(),()))))
    payload=(a.datum(()),t)
    check('missing_premise_rejected',rejects(lambda:Q.replay(a,m,g,Q.proof(a,g,'elementary-replace',payload,()))))
    check('wrong_value_rejected',rejects(lambda:Q.replay(a,m,g,Q.proof(a,g,'elementary-replace',(a.datum(()),f),(proof,)))))
    check('arbitrary_rule_rejected',rejects(lambda:Q.replay(a,m,t,Q.proof(a,t,'domain-fold',(),()))))
    check('local_proof_accepts',Q.replay(a,m,g,Q.proof(a,g,'elementary-replace',payload,(proof,))))
    with tempfile.TemporaryDirectory(dir=root/'dev') as td:
        td=Path(td)
        mission={'schema':'psolver-v185','kind':'evaluate','parameters':{'L':0,'H':3,'v':2},'term':'exists(x,integers(L,H),x==v)'}
        data=td/'input.json'; data.write_text(json.dumps(mission))
        config=root/'dev'/'config.json'
        def worker(directory,extra=(),cfg=config,inp=data,expect=0):
            r=subprocess.run([sys.executable,'-B','-m','psolve.worker','--input',str(inp),'--config',str(cfg),'--directory',str(td/directory),*extra],capture_output=True,text=True)
            if r.returncode!=expect:raise RuntimeError((directory,r.returncode,r.stderr,r.stdout))
            return json.loads((td/directory/'result.json').read_text()) if expect==0 else None
        cold=worker('cold');paused=worker('sliced',('--slice-expansions','1'))
        check('pause_not_certified',paused['status']=='paused' and not paused['verified'])
        hot=worker('sliced',('--resume',))
        check('cold_exposed_claim_replayed',cold['status']=='certified_claim' and cold['verified'])
        check('resumed_exposed_claim_replayed',hot['status']=='certified_claim' and hot['verified'])
        check('resume_exact_paid_certificate',all(cold[k]==hot[k] for k in ('certificate','paid','counts','search','replay_paid')))
        check('resume_exact_log',(td/'cold'/'events.jsonl').read_bytes()==(td/'sliced'/'events.jsonl').read_bytes())
        check('empty_derived_library',cold['search']['derived_library_size']==0)
        different=td/'different.json';different.write_text(json.dumps({**mission,'parameters':{'L':0,'H':3,'v':3}}))
        worker('sliced',('--resume',),inp=different,expect=1)
        check('foreign_checkpoint_refused',True)
        denied=td/'denied.json';denied.write_text(json.dumps({**mission,'parameters':{},'term':'2**3==8'}))
        abstain=worker('denied',inp=denied)
        check('denied_expression_unresolved',abstain['status']=='unresolved' and not abstain['verified'])
        cap=td/'cap.json';cap.write_text(json.dumps({**json.loads(config.read_text()),'paid_cap':50}))
        capped=worker('cap',cfg=cap)
        check('work_cap_not_certified',not capped['verified'] and capped['status']=='unresolved' and capped['paid']<=50)
        results['cold_metrics']={k:cold[k] for k in ('paid','replay_paid','search')}
if __name__=='__main__':
    try:run()
    finally:print(json.dumps(results,indent=2,sort_keys=True))

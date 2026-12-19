"""Supplemental controls: direct V155 parity and cross-source-only transfer."""
import json,time
from psolve import factor_population as FP,compose_agenda as A,reasoning as R,lane_tasks as L,symbolic_control as M
from v156_stress import setup,source
from v157_experiment import ROOT,F,runtime,cube,save,cert,solve,independent_cube
def main():
    f,p,n,l=setup();t=cube('independent');c=A.context(t,{'dimension':3},f['assignment_cap'])
    r=FP.Population([c],tuple(f['arms']),f,l,'round_robin',p,n)
    start=time.monotonic();stop=r.advance(F['stage_trials'],force=True);elapsed=time.monotonic()-start
    program=A.distill(c,R.decode(r.best['expanded']))
    baseline=r.checked[program['name']]['checks'][0]['certificate']
    used=json.loads((ROOT/'direct_cube3_certificate.json').read_text())
    assert A.canonical(baseline)==A.canonical(used)
    primary=json.loads((ROOT/'population.json').read_text())
    scope=next(s for s in primary['scopes'] if R.decode(s['cohort'])==L.sources([c]))
    assert scope['spent']==r.spent and A.canonical(scope['steps'])==A.canonical(r.steps)
    save('control_direct',dict(spent=r.spent,stop=stop,score=M.score(r.best),program=program['name'],same_steps=True,same_certificate=True,wall_seconds=elapsed))
    # Fresh runtime receives ONLY the discovered cap-set program, which
    # must be rechecked in this population before it can be acquired.
    r=runtime();checked=json.loads((ROOT/'cold_cap3_certificate.json').read_text())
    cap=A.context(source(),{'N':3},f['assignment_cap']);e,_=A.execute(cap,checked['program'])
    pid=r.pop.submit(L.proof_descriptor(L.sources([cap]),e));r.pop.step(pid);r.adopt(pid,True)
    start=time.monotonic();s=r.request(t,{'dimension':4});assert s.advance(0)=='represented'
    elapsed=time.monotonic()-start;c=cert(r,s,'cross_source_only');assert c['program']==checked['program']
    assert s.attempts[0]['origin']==pid and s.spent==0 and len(r.scopes)==0
    opt=solve(r,s);truth=independent_cube('independent',4);assert opt['solve']['lower']==truth==opt['solve']['upper']
    save('cross_source_only',dict(session=s.report(),origin=pid,wall_seconds=elapsed,independent_exact=truth,solve=opt,events=r.pop.events))
    print('direct parity',M.score(r.best) if hasattr(r,'best') else 'checked','cross-source',s.spent,truth,flush=True)
if __name__=='__main__':main()

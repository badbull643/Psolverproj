"""Frozen optimization controls and unchanged V124 scoped evaluations."""
from pathlib import Path
import hashlib,itertools,json,os,time
from unittest.mock import patch
from psolve import proofopt as P,scoped as C, terms as T,reasoning as R,obligations as O,synthesis as Y,lemmas as L,equivalence as E,termops as TO
from test_proofopt import joint_state,gr,unname_chain
from test_information import ctx
from test_lemmas import train

def run_synthesis(goal,grammar,depth):
    start=time.perf_counter();r=Y.synthesize(goal,{},grammar,max_depth=depth)
    if r.program:
        if goal.kind=='fact':assert R.same(r.program.run(),goal.target)
        else:assert r.certificate.verify(goal.context,{})
    return dict(seconds=time.perf_counter()-start,result=r.to_data(),actions=None if r.path is None else len(r.path),kernel_steps=None if r.program is None else len(r.program.steps))

def projections(report):
    if report['bundle'] is None:return []
    return [dict(kept=list(keep),program=p.to_data()) for keep,p in (P.project_context(report['bundle'],i) for i in range(len(report['bundle']['results'])))]

def main():
    D=Path('runs/v125_development');fixture=Path('tests/fixtures/v125_optimization_cases.json')
    freeze=hashlib.sha256(fixture.read_bytes()).hexdigest();assert freeze==(D/'optimization_freeze.txt').read_text().split()[0]
    cases=json.load(open(fixture))['cases'];ls=L.Library.from_data(json.load(open(D/'promoted_information_lemmas.json'))).lemmas
    rs=E.Library.from_data(json.load(open(D/'promoted_shared_rewrites.json'))).schemes
    fixed=[]
    for case in cases:
        context=O.context_from_data(case['context']);targets=R.decode(case['targets'])
        row=dict(case=case)
        if case['name']=='joint_dag_sharing':
            c,g,state,path,ts=joint_state();assert c.to_data()==context.to_data() and R.same(ts,targets)
            snapshot=state.scope.snapshot();archive=P.from_snapshot(snapshot)
            row.update(snapshot=snapshot,path=R.encode(path),grammar=g.to_data(),
                       independent=[P.optimize(archive,(t,),'steps') for t in targets])
        else:
            g=gr(targets,train()[0])
            collection=P.collect(context,g,targets,case['depth'],128)
            archive=collection['archive'];row['collection']=collection
        row['archive']=archive;row['objectives']={}
        for objective in ('steps','information','work'):
            r=P.optimize(archive,targets,objective,case.get('available'))
            row['objectives'][objective]=dict(report=r,projections=projections(r))
            if objective in case['expected']:assert r['score']==case['expected'][objective]
        if case['name']=='information_vs_steps':
            row['filtered']=[dict(available=list(a),report=P.optimize(archive,targets,'steps',available=a)) for a in ((0,1),(2,),(0,))]
            row['limited']=P.optimize(archive,targets,limits=P.Limits(options_per_fact=1))
        fixed.append(row)
    # Earlier target construction is preserved; a cheaper premise proof
    # accepted later recombines with the already recorded mathematical edge.
    a,b,c=map(T.var,'abc');prem=a<=b;target=a<=c
    context=ctx((T.named('long',T.named('inner',prem)),T.named('short',prem),b<=c))
    grammar=gr((target,),train()[0]);state=Y.initial(context,grammar)
    state,path,_=unname_chain(state,grammar,0,2)
    action=next(('information',r[0][0]) for r in state.scope.catalog() if r[0][3]==O.key(target))
    state=Y.apply_action(state,action,grammar);path=path+(action,)
    before=state.scope.snapshot();first=state.scope.program(len(state.facts)-1)
    after=Y.apply_action(state,('unname',1,0),grammar)
    after_snap=after.scope.snapshot();optimized=P.optimize(P.from_snapshot(after_snap),(target,),'steps')
    assert len(first.steps)==3 and optimized['score']==2 and optimized['bundle']['dependencies']==[1,2]
    retention=dict(context=context.to_data(),grammar=grammar.to_data(),path=R.encode(path),before=before,after=after_snap,
                   baseline=first.to_data(),optimized=optimized,metrics=after.scope.metrics(),
                   integrated=Y._program(context,after,len(after.facts)-1).to_data())
    # Unchanged 12-case fixed development suite, no new promotions.
    old=Y.Grammar(lemmas=ls,rewrites=rs,information=True,incremental=True)
    new=Y.Grammar(lemmas=ls,rewrites=rs,information=True,incremental=True,optimize_proofs=True)
    prior_fixture=Path('tests/fixtures/v124_scoped_evaluation.json')
    assert hashlib.sha256(prior_fixture.read_bytes()).hexdigest()==(D/'evaluation_freeze.txt').read_text().split()[0]
    inherited=[]
    for case in json.load(open(prior_fixture))['cases']:
        goal=Y.Goal.from_data(case['goal']);a0=run_synthesis(goal,old,case['depth']);b0=run_synthesis(goal,new,case['depth'])
        assert a0['result']['status']==b0['result']['status']==case['expected']
        inherited.append(dict(case=case,v124=a0,v125=b0))
    # Ordinary integer-set integration with the same nominal session time.
    bounds=[];s,x=T.var('S'),T.var('x');body=T.forall(x,s,x<=x*x+0+0)&T.forall(x,s,x*x<=7)
    for size in (2,3):
        dom=T.subsets(T.integers(1,None),size);o=O.UpperBoundObligation.create('S',dom,body)
        result=run_synthesis(Y.Goal(o),new,6);assert result['result']['certificate']['limit']==7
        with patch.dict(os.environ,{'PSOLVE_SYMBOLIC_LIBRARY':str((D/'v119_promoted_library.json').resolve()),'PSOLVE_LEMMA_LIBRARY':str((D/'promoted_information_lemmas.json').resolve()),'PSOLVE_REWRITE_LIBRARY':str((D/'promoted_shared_rewrites.json').resolve()),'PSOLVE_PROOF_OPTIMIZATION':'1'}):
            TO.OBLIGATIONS.clear();TO.DERIVED.clear();TO._SEEN.clear()
            red=TO.SetReduction('S',dom,body);decision=red.decide({});evidence=list(TO.OBLIGATIONS)
        oracle=next((v for v in itertools.combinations(range(1,8),size) if T.fast(body)({'S':frozenset(v)})),None)
        assert decision is None or decision==(oracle is not None)
        bounds.append(dict(size=size,solve=result,decision=decision,oracle=oracle,evidence=evidence))
    print(json.dumps(dict(fixture_sha256=freeze,fixed=fixed,late_retention=retention,inherited=inherited,bounds=bounds),indent=2))
if __name__=='__main__':main()

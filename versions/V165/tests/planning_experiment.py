"""Frozen V129 controls, forward ablation, and ordinary reducer integration."""
from pathlib import Path
import json,hashlib,itertools,os
from unittest.mock import patch
from psolve import planning as B,proofopt as P,terms as T,reasoning as R,obligations as O,synthesis as Y,scoped as SC,termops as TO,definitions as D
from test_planning import case,report,libraries,ctx
from test_procedures import upper_source
ROOT=Path('runs/v129_development')
def main():
    f=Path('tests/fixtures/v129_backward_planning.json');digest=hashlib.sha256(f.read_bytes()).hexdigest();assert digest==(ROOT/'evaluation_freeze.txt').read_text().split()[0]
    # All exported definitions are selected and certified independently of
    # these concrete transfers. The sign definition is a separate exposed
    # abstract contract. All other guarded definitions originate in V128.
    scale,sign,trade,upper=libraries()
    library=D.Library((scale,sign,*trade,upper))
    (ROOT/'planning_library.json').write_text(json.dumps(library.to_data(),indent=2))
    rows=[]
    for spec in json.loads(f.read_text())['cases']:
        name=spec['id'];c,ts,g=case(name);d,r=report(name)
        assert B.verify_report(d,r);row=dict(case=spec,descriptor=d,selection=r);rows.append(row)
        if spec.get('expected')=='proved':assert r['bundle']
        elif 'expected' in spec:assert r['status']==spec['expected']
        if 'minimum_steps' in spec:assert r['score']==spec['minimum_steps']
        if 'kernel_steps' in spec:assert r['score']==spec['kernel_steps']
        if 'requires' in spec:assert [s['operation'] for s in r['bundle']['steps']]==spec['requires']
        if name=='information_tradeoff':
            s=B.select(d,'information');row['information']=s
            assert (r['score'],s['score'],s['bundle']['costs']['steps'])==(spec['expected_steps'],spec['expected_information'],spec['minimum_information_steps'])
        if name=='shared_joint':
            singles=[dict(descriptor=B.descriptor(c,(t,),g)) for t in ts]
            for a in singles:a['selection']=B.select(a['descriptor'])
            assert r['score']==spec['joint_steps'] and sum(a['selection']['score'] for a in singles)==spec['separate_steps']
            assert r['stats']['leaf_cache_hits']>0;row['separate']=singles
        if spec.get('cycle_rejections'):assert r['stats']['cycle_rejections']>0
        if name in ('recursive_guards','prior_procedure_leaf','quantified_transfer'):
            goal=Y.Goal(c) if name=='quantified_transfer' else Y.Goal(c,'fact',ts[0])
            rows0=[]
            for opt in (False,True):
                g0=Y.Grammar(definitions=g.definitions,procedures=g.procedures,planning=True,plan_direct=False,information=opt,incremental=opt,optimize_proofs=opt)
                sol=Y.synthesize(goal,{},g0,max_depth=1)
                assert sol.path and sol.path[0][0]=='plan'
                st=Y.replay_path(c,sol.path,Y.goal_grammar(goal,g0))
                assert R.same(sol.program.run(),ts[0])
                if opt:SC.verify_snapshot(st.scope.snapshot())
                rows0.append(dict(result=sol.to_data(),scope=st.scope.snapshot() if opt else None))
            base=Y.synthesize(goal,{},g.without('planning'),max_depth=1)
            deeper=Y.synthesize(goal,{},g.without('planning'),max_depth=4)
            assert deeper.program
            if 'forward_depth_one' in spec:assert base.status==spec['forward_depth_one']
            row.update(synthesis=rows0,forward_one=base.to_data(),forward_deeper=deeper.to_data())
        if name=='recursive_guards':
            a=B.descriptor(c,ts,g,available=(0,));row['unavailable']=dict(descriptor=a,selection=B.select(a))
            assert row['unavailable']['selection']['bundle'] is None
    # Separate exact arithmetic guard discharge; no sign-strengthening
    # definition is included, so the existing algebra checker proves it.
    p,q,h=map(T.var,'pqh');t=h*p<=h*q;c=ctx((p<=q,1<=h),(t,))
    g=Y.Grammar(definitions=(scale,),planning=True)
    d=B.descriptor(c,(t,),g);r=B.select(d);assert r['score']==2
    direct=dict(descriptor=d,selection=r)
    bounds=[]
    for size in (2,18):
        context=upper_source(17,size,('NewSet','newElement'),'new wrapper')
        with patch.dict(os.environ,{'PSOLVE_DEFINITION_LIBRARY':str((ROOT/'planning_library.json').resolve()),'PSOLVE_BACKWARD_PLANNING':'1'}):
            TO.OBLIGATIONS.clear();TO.DERIVED.clear();TO._SEEN.clear()
            red=TO.SetReduction(context.set_name,context.domain,context.body);decision=red.decide({});ev=list(TO.OBLIGATIONS)
        oracle=next((xs for xs in itertools.combinations(range(1,18),size) if T.fast(context.body)({'NewSet':frozenset(xs)})),None)
        assert decision==(oracle is not None) and any(e.get('plan_actions',0)>0 for e in ev),ev
        bounds.append(dict(context=context.to_data(),decision=decision,oracle=oracle,evidence=ev))
    print(json.dumps(dict(fixture_sha256=digest,cases=rows,direct=direct,bounds=bounds,library=library.to_data()),indent=2))
if __name__=='__main__':main()

"""Frozen V127 contract controls, searched before any concrete transfer inputs."""
from pathlib import Path
import json,hashlib
from psolve import definitions as D,procedures as V,terms as T,reasoning as R,obligations as O,synthesis as Y,scoped as C
from test_definitions import contracts,transfer,concrete,selected

ROOT=Path('runs/v127_development')
def main():
    f=Path('tests/fixtures/v127_definition_contracts.json');digest=hashlib.sha256(f.read_bytes()).hexdigest()
    assert digest==(ROOT/'evaluation_freeze.txt').read_text().split()[0]
    cases=json.loads(f.read_text())['cases'];rows=[];certificates=[]
    # All search, selection, and certification happen before concrete transfers.
    for case in cases:
        name=case['id'];cs=contracts(name)
        d=D.descriptor(cs,limits=D.Limits(max_steps=case['instruction_bound'],max_states=case.get('max_states',4096)))
        r=D.select(d,objective='work' if name=='equation_rewrite' else 'steps')
        row=dict(case=case,descriptor=d,selection=r)
        if 'expected' in case:assert r['status']==case['expected']
        if 'expected_steps' in case:
            assert r['certificates'][0]['costs']['steps']==case['expected_steps']
        if name=='independent_vs_shared':
            assert r['certificates'][0]['costs']['information']==case['expected_support']
        if name=='work_information_trade':
            info=D.select(d,'information');work=D.select(d,'work')
            assert info['score']==case['expected_information'] and work['score']==case['expected_work']
            row.update(information=info,work=work,restricted=D.select(d,available=(2,)),unavailable=D.select(d,available=(0,)),
                       equivalence=D.equivalent_on(cs[0],selected(r),selected(work)))
            kept,projected=D.project(cs[0],selected(work));row['projection']=dict(kept=list(kept),certificate=projected)
            certificates.extend(info['certificates']+work['certificates']+[projected])
        if name=='direct_or_wrapped':
            coverage=D.select(d,'coverage');full=D.select(d,min_coverage=2);port=D.portfolio(d)
            assert coverage['score']==case['expected_single_max_coverage'] and full['score'] is None and len(port['selected'])==case['expected_portfolio_size']
            assert len({D.canonical(c['contract']) for c in port['certificates']})==case['expected_max_coverage']
            row.update(coverage=coverage,full=full,portfolio=port);certificates.extend(port['certificates'])
        certificates.extend(r['certificates']);rows.append(row)
    a,b,c,d=map(D.hole,range(4));chain=D.Contract((a<=b,b<=c,c<=d),(a<=d,))
    old=V.Library.from_data(json.loads(Path('runs/v126_development/procedure_library.json').read_text()))
    lib=V.Library((old.procedures[0],));limit=D.Limits(max_steps=2,max_premises=2)
    base=D.descriptor((chain,),limits=limit,operations=('algebra',))
    imported=D.descriptor((chain,),library=lib,limits=limit,operations=('algebra',))
    explicit=D.descriptor((chain,),intermediates=(a<=c,),limits=limit,operations=('algebra',))
    reuse=[dict(descriptor=x,report=D.select(x)) for x in (base,imported,explicit)]
    assert [x['report']['score'] for x in reuse]==[None,2,2]
    certificates.extend(reuse[1]['report']['certificates'])
    library=D.Library.from_certificates(certificates)
    (ROOT/'definition_library.json').write_text(json.dumps(library.to_data(),indent=2))
    for row in rows:
        name=row['case']['id'];r=row['selection']
        if name in ('mixed_contract','independent_vs_shared','equation_rewrite'):
            context,ix,expected=transfer(name);result=D.dispatch(r['certificates'],context,ix)
            assert result['status']=='proved' and R.same(R.decode(result['invocation']['outputs']),expected)
            lib=D.Library.from_certificates(r['certificates']);g=Y.Grammar(definitions=lib.definitions,information=True,incremental=True,optimize_proofs=True)
            syntheses=[]
            for j,t in enumerate(expected):
                g0=Y.Goal(context,'fact',t);sol=Y.synthesize(g0,{},g,max_depth=1)
                assert sol.program and sol.path[0][0].startswith('definition_') and R.same(sol.program.run(),t)
                st=Y.replay_path(context,sol.path,Y.goal_grammar(g0,g))
                C.verify_snapshot(st.scope.snapshot())
                syntheses.append(dict(result=sol.to_data(),scope=st.scope.snapshot()))
            row.update(transfer=result,syntheses=syntheses)
            if name=='mixed_contract':
                row['missing_sorts']=dict(context=concrete(context.premises,False).to_data(),indices=list(ix),
                                          status=D.dispatch(r['certificates'],concrete(context.premises,False),ix)['status'])
                assert row['missing_sorts']['status']=='no_applicable_contract'
        elif name=='work_information_trade':
            x,z=map(T.var,'xz');context=concrete((T.named('outer',T.named('inner',x<=z)),))
            cert=row['projection']['certificate'];row['projection']['invocation']=D.invoke(cert,context,(0,))
        elif name=='direct_or_wrapped':
            x,y=map(T.var,'xy');A=x<=y
            row['dispatches']=[D.dispatch(row['portfolio']['certificates'],concrete(ps),(0,1)) for ps in ((A,T.named('new',A)),(T.named('new',A),A))]
            assert all(x['status']=='proved' for x in row['dispatches'])
    # Additional exposed controls: nontrivial guarded bodies and concrete
    # transfer of a synthesized body whose intermediate was not requested.
    x,y,z,w=map(T.var,'xyzw');fresh=concrete((T.wrap(True),z<=w,x<=y,y<=z))
    reuse[1]['transfer']=D.dispatch(reuse[1]['report']['certificates'],fresh,(2,3,1))
    assert reuse[1]['transfer']['status']=='proved' and R.same(R.decode(reuse[1]['transfer']['invocation']['outputs']),(x<=w,))
    A=a<=b;B=b<=c
    extra_contracts=(D.Contract((D.named(0,A),D.named(1,D.named(2,B))),(A,)),
                     D.Contract((D.named(1,D.named(2,B)),D.named(0,A)),(A,)))
    extra_data=D.descriptor(extra_contracts,limits=D.Limits(max_steps=1))
    extra=D.portfolio(extra_data);assert R.decode(extra['score'])==(2,2,2)
    p1=T.named('A',x<=y);p2=T.named('outer',T.named('inner',y<=z))
    calls=[D.dispatch(extra['certificates'],concrete(ps),(0,1)) for ps in ((p1,p2),(p2,p1))]
    assert all(q['status']=='proved' and R.same(R.decode(q['invocation']['outputs']),(x<=y,)) for q in calls)
    print(json.dumps(dict(fixture_sha256=digest,cases=rows,imported_schema_controls=reuse,
                          additional_guarded_portfolio=dict(descriptor=extra_data,portfolio=extra,dispatches=calls),library=library.to_data()),indent=2))
if __name__=='__main__':main()

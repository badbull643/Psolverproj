"""Frozen V126 transfer controls; all definitions built before evaluating targets."""
from pathlib import Path
import hashlib,json,os,itertools
from unittest.mock import patch
from psolve import procedures as V,terms as T,reasoning as R,obligations as O,synthesis as Y,lemmas as L,termops as TO
from test_procedures import mixed_source,rewrite_source,bound_program,joint_source,composition,target_for,ctx,upper_source
from test_lemmas import train

D=Path('runs/v126_development')
def main():
    f=Path('tests/fixtures/v126_procedure_transfer.json');digest=hashlib.sha256(f.read_bytes()).hexdigest();assert digest==(D/'evaluation_freeze.txt').read_text().split()[0]
    sources={'mixed':mixed_source(),'rewrite':rewrite_source(),'bound':bound_program()}
    definitions={name:V.from_program(p)[0] for name,p in sources.items()}
    second=mixed_source('def','second training')
    learner=V.Learner();learner.observe(sources['mixed']);learner.observe(second)
    promoted=learner.promote();assert promoted.procedures[0].name==definitions['mixed'].name
    bundle=joint_source();definitions['joint']=V.from_bundle(bundle)[0]
    raw,pieces,tr=composition()
    a,b,c=map(T.var,'ghi');source=ctx((T.named('composition training',(a<=b)&(b<=c)),))
    composed=V.synthesize_definition(Y.Goal(source,'fact',a<=c),V.Library((*pieces,tr)),max_depth=3)
    definitions['composition']=V.Procedure.from_data(composed['definition'])
    assert len(definitions['composition'].code)==4 and len(V.Procedure.from_data(composed['optimization']['source']).code)==5
    manual,manual_report=V.optimize(raw);assert len(manual.code)==4
    # Freeze exact library before seeing transfer inputs.
    library=V.Library(tuple(definitions.values()))
    lib_path=D/'procedure_library.json';lib_path.write_text(json.dumps(library.to_data(),indent=2))
    rows=[]
    for case in json.load(open(f))['cases']:
        p=definitions[case['family']];context,targets=target_for(case)
        bindings=p.choices(context);q=p.applicability();env={'context_data':V.canonical(context.to_data())}
        assert T.evaluate(q,env)==T.fast(q)(env)==frozenset(bindings)
        row=dict(case=case,context=context.to_data(),targets=R.encode(targets),procedure=p.name,query=R.encode(q),bindings=R.encode(bindings))
        if case['expected']=='no_applicable_binding':
            assert not bindings;rows.append(row);continue
        assert len(bindings)==1
        ss,rs,ff=p.expand(context,bindings[0])
        expected=targets or tuple(ff[i] for i in rs)
        assert R.same(tuple(ff[i] for i in rs),expected)
        row['joint']=dict(steps=[st.to_data() for st in ss],results=list(rs),outputs=R.encode(expected))
        key='joint_kernel_steps' if 'joint_kernel_steps' in case else 'optimized_steps' if 'optimized_steps' in case else 'kernel_steps'
        assert len(ss)==case[key]
        if case['family']=='composition':
            rsteps,rrefs,rfacts=raw.expand(context,bindings[0])
            assert len(rsteps)==case['raw_steps'] and R.same(tuple(rfacts[i] for i in rrefs),expected)
            row['raw']=dict(steps=[s.to_data() for s in rsteps],results=list(rrefs))
        g=Y.Grammar(procedures=(p,))
        g0=Y.Grammar()
        if case['family'] in ('mixed','composition'):
            # Fair previous capability baseline: existing learned mathematical
            # transitivity plus logical primitive actions, same with procedure.
            g0=Y.Grammar(lemmas=train()[0]);g=Y.Grammar(lemmas=g0.lemmas,procedures=(p,))
        row['syntheses']=[]
        for i,target in enumerate(expected):
            goal=Y.Goal(context) if case['family']=='bound' else Y.Goal(context,'fact',target)
            r=Y.synthesize(goal,{},g,max_depth=1)
            assert r.program and r.path[0][0]==p.name and len(r.path)==1
            base=Y.synthesize(goal,{},g0,max_depth=1)
            deeper=Y.synthesize(goal,{},g0,max_depth=6,max_states=512)
            if case['family']!='rewrite':assert deeper.program
            if case['family']=='bound':assert r.certificate.verify(context,{}) and r.certificate.limit==case['bound']
            row['syntheses'].append(dict(new=r.to_data(),baseline_one=base.to_data(),baseline_deeper=deeper.to_data()))
        rows.append(row)
    # Existing ordinary set reducer consumes a configured V126 catalog.
    bounds=[]
    for size in (2,12):
        context=upper_source(11,size,('U','x'),'new bound wrapper')
        with patch.dict(os.environ,{'PSOLVE_PROCEDURE_LIBRARY':str(lib_path.resolve())}):
            TO.OBLIGATIONS.clear();TO.DERIVED.clear();TO._SEEN.clear()
            red=TO.SetReduction(context.set_name,context.domain,context.body);decision=red.decide({});evidence=list(TO.OBLIGATIONS)
        oracle=next((xs for xs in itertools.combinations(range(1,12),size) if T.fast(context.body)({'U':frozenset(xs)})),None)
        assert decision==(oracle is not None)
        assert any(e.get('procedure_actions',0)>0 for e in evidence),evidence
        bounds.append(dict(context=context.to_data(),decision=decision,oracle=oracle,evidence=evidence))
    print(json.dumps(dict(fixture_sha256=digest,library=library.to_data(),source_programs={n:p.to_data() for n,p in sources.items()},
                          learner_second=second.to_data(),promoted=promoted.to_data(),joint_source=bundle,
                          composition_source=composed,composition_components=V.Library((*pieces,tr)).to_data(),
                          manual_optimization=manual_report,cases=rows,bounds=bounds),indent=2))

if __name__=='__main__':main()

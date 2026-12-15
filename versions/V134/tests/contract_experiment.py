"""Frozen exposed contract discovery controls and separate transfer."""
import hashlib,json,itertools,os
from pathlib import Path
from unittest.mock import patch
from psolve import contracts as C,definitions as D,terms as T,reasoning as R,synthesis as Y,scoped as SC,obligations as O
from psolve import termops as TO
from test_contracts import examples,select,transfer,example
from test_procedures import upper_source
ROOT=Path('runs/v128_development')
def main():
    fixture=Path('tests/fixtures/v128_contract_discovery.json')
    digest=hashlib.sha256(fixture.read_bytes()).hexdigest()
    assert digest==(ROOT/'evaluation_freeze.txt').read_text().split()[0]
    rows=[];certs=[]
    for case in json.loads(fixture.read_text())['cases']:
        name=case['id'];d,r=select(name,'work' if name=='linked_sort' else 'information')
        row=dict(case=case,descriptor=d,selection=r);rows.append(row)
        if 'expected' in case:assert r['status']==case['expected']
        if not r['selected']:continue
        rec=r['selected'];C.verify_record(rec);certs.append(rec['certificate'])
        if 'expected_information' in case:assert rec['costs']['information']==case['expected_information']
        if 'expected_instructions' in case:assert rec['costs']['steps']==case['expected_instructions']
        if 'expected_missing_guards' in case:
            assert rec['missing_count']==case['expected_missing_guards'];row['unconditional']=C.select(d)
            assert row['unconditional']['score'] is None
        if name=='minimum_support':
            s=C.select(d,'steps');assert s['score']==case['expected_shortest_instructions']
            assert s['selected']['costs']['information']==case['expected_shortest_support'];row['shortest']=s;certs.append(s['selected']['certificate'])
    # The upper-bound family is an additional exposed integration control.
    a,b=upper_source(7),upper_source(11,names=('U','x'),label='second')
    es=tuple(C.Example(O.FactContext(e.assumptions,e.numeric_symbols),(T.var(e.element)<=n,)) for e,n in ((a,7),(b,11)))
    upper_d=C.descriptor(es);upper_r=C.select(upper_d);d,r=upper_d,upper_r;assert r['selected']['costs']['steps']==3
    C.verify_record(r['selected']);certs.append(r['selected']['certificate'])
    library=D.Library.from_certificates(certs)
    (ROOT/'contract_library.json').write_text(json.dumps(library.to_data(),indent=2))
    old=D.Library.from_data(json.loads(Path('runs/v127_development/definition_library.json').read_text()))
    combined=D.Library(tuple({p.name:p for p in (*old.definitions,*library.definitions)}.values()))
    (ROOT/'combined_definition_library.json').write_text(json.dumps(combined.to_data(),indent=2))
    # All concrete transfer cases are created after selection and export.
    for row in rows:
        name=row['case']['id'];r=row['selection']
        if name in ('family_alignment','guard_repair','quantified_contract','linked_sort'):
            cert=r['selected']['certificate'];e,ix=transfer(name)
            inv=D.dispatch([cert],e.context,ix)
            assert inv['status']=='proved' and R.same(D.verify_invocation(cert,inv['invocation']),e.outputs)
            row['transfer']=inv
            g=Y.Grammar(definitions=D.Library.from_certificates([cert]).definitions,information=True,incremental=True,optimize_proofs=True)
            goal=Y.Goal(e.context,'fact',e.outputs[0]);sol=Y.synthesize(goal,{},g,max_depth=1)
            assert sol.program and sol.path[0][0].startswith('definition_') and R.same(sol.program.run(),e.outputs[0])
            s=Y.replay_path(e.context,sol.path,Y.goal_grammar(goal,g))
            row['synthesis']=dict(result=sol.to_data(),scope=s.scope.snapshot())
        if name in ('guard_repair','strict_guard_repair'):
            e=examples(name)[0];cert=r['selected']['certificate'];rec=r['selected'];ix=tuple(rec['examples'][0]['indices'])
            bad=tuple(i for i in ix if i<len(e.context.assumptions))
            if len(bad)<len(ix):bad=tuple(0 if i>=len(e.context.assumptions) else i for i in ix)
            status=D.dispatch([cert],e.context,bad)['status'];assert status=='no_applicable_contract'
            row['rejection']=dict(context=e.context.to_data(),indices=bad,status=status)
        if name=='guard_repair':
            p,q,h=map(T.var,'pqh')
            for tag,ps in (('discharged',(p<=q,1<=h)),('unresolved',(p<=q,))):
                e=example(ps,h*p<=h*q);out=C.discharge(cert,e.context,e.outputs,(0,None))
                assert out['status']==('proved' if tag=='discharged' else 'unresolved_requirement')
                row[tag]=dict(example=e.to_data(),known=[0,None],result=out)
    bounds=[]
    for size in (2,14):
        ctx=upper_source(13,size,('F','fresh'),'novel bound')
        with patch.dict(os.environ,{'PSOLVE_DEFINITION_LIBRARY':str((ROOT/'contract_library.json').resolve())}):
            TO.OBLIGATIONS.clear();TO.DERIVED.clear();TO._SEEN.clear()
            red=TO.SetReduction(ctx.set_name,ctx.domain,ctx.body);decision=red.decide({});ev=list(TO.OBLIGATIONS)
        oracle=next((xs for xs in itertools.combinations(range(1,14),size) if T.fast(ctx.body)({'F':frozenset(xs)})),None)
        assert decision==(oracle is not None) and any(e.get('definition_actions',0)>0 for e in ev),ev
        bounds.append(dict(context=ctx.to_data(),decision=decision,oracle=oracle,evidence=ev))
    print(json.dumps(dict(fixture_sha256=digest,cases=rows,library=library.to_data(),upper_bound=dict(descriptor=upper_d,selection=upper_r,bounds=bounds)),indent=2))
if __name__=='__main__':main()

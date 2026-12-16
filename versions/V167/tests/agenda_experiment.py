"""Frozen V130 exposed controls; distinct plan training and transfer."""
import json,hashlib,itertools,os
from pathlib import Path
from unittest.mock import patch
from psolve import agenda as A,distill as F,planning as B,definitions as D,terms as T,reasoning as R,obligations as O,proofopt as P,synthesis as Y,scoped as SC,termops as TO
from test_agenda import case,report,hidden,second_context,generation1,generation2,FAST
from test_procedures import upper_source
from test_planning import libraries
ROOT=Path('runs/v130_development')
def main():
    f=Path('tests/fixtures/v130_symbolic_agenda.json');digest=hashlib.sha256(f.read_bytes()).hexdigest()
    assert digest==(ROOT/'evaluation_freeze.txt').read_text().split()[0]
    rows=[]
    for spec in json.loads(f.read_text())['cases']:
        name=spec['id']
        if name=='distillation':
            data,r,first=generation1();data2,r2,second=generation2(first)
            assert r['score']==3 and r2['score']==5
            assert all(any(c['definition']==first.name for c in a['report']['calls']) for a in json.loads(data2)['items'])
            # Only after both promotion rounds, construct fresh transfer.
            lib=D.Library((first,second));(ROOT/'distilled_library.json').write_text(json.dumps(lib.to_data(),indent=2))
            g=Y.Grammar(definitions=(first,),rules=())
            e,ts,_=hidden('uvw',('new outer','new inner'),True);g0=Y.Goal(e,'fact',ts[0])
            s=Y.synthesize(g0,{},g,max_depth=1);assert s.path[0][0]==first.name
            e2,ts2,_=second_context('lmno',('new1','new2','new3'),g)
            s2=Y.synthesize(Y.Goal(e2,'fact',ts2[0]),{},Y.Grammar(definitions=(second,),rules=()),max_depth=1);assert s2.path[0][0]==second.name
            rows.append(dict(case=spec,generations=[dict(descriptor=data,selection=r,transfer=s.to_data()),dict(descriptor=data2,selection=r2,transfer=s2.to_data())],library=lib.to_data()))
            continue
        c,ts,g=case(name);d,r=report(name);assert A.verify_report(d,r)
        row=dict(case=spec,descriptor=d,selection=r);rows.append(row)
        if 'expected_steps' in spec:assert r['score']==spec['expected_steps']
        if spec.get('expected')=='no_proof':assert r['bundle'] is None
        if spec.get('expected')=='unresolved_budget':assert r['status']=='unresolved_budget'
        if name in ('hidden_middle','recursive_hidden_middle'):
            base=B.descriptor(c,ts,g.without('agenda'));prior=B.select(base);assert prior['status']=='no_plan_in_grammar'
            full=A.descriptor(c,ts,g);alt=A.select(full);assert alt['score']==r['score']
            row.update(v129=dict(descriptor=base,selection=prior),full=dict(descriptor=full,selection=alt))
        if name=='joint_shared':
            separate=[dict(descriptor=A.descriptor(c,(t,),g,FAST)) for t in ts]
            for a in separate:a['selection']=A.select(a['descriptor'])
            assert r['score']==spec['expected_joint_steps'] and sum(a['selection']['score'] for a in separate)==spec['expected_separate_steps']
            row['separate']=separate
        if name in ('hidden_middle','recursive_hidden_middle','quantified_leaf'):
            g0=Y.Goal(c) if name=='quantified_leaf' else Y.Goal(c,'fact',ts[0])
            ss=[]
            for scope in (False,True):
                g1=Y.Grammar(definitions=g.definitions,procedures=g.procedures,rules=g.rules,planning=True,agenda=True,plan_direct=False,information=scope,incremental=scope,optimize_proofs=scope)
                sol=Y.synthesize(g0,{},g1,max_depth=1);assert sol.path==(('plan',0),);assert R.same(sol.program.run(),ts[0])
                st=Y.replay_path(c,sol.path,Y.goal_grammar(g0,g1));ss.append(dict(result=sol.to_data(),scope=st.scope.snapshot() if scope else None))
            row['synthesis']=ss
            if name=='hidden_middle':
                ab=Y.synthesize(g0,{},g.without('agenda'),max_depth=1);assert ab.program is None
                row['ablation']=ab.to_data()
    # Opt-in agenda is actually invoked by the ordinary set reducer.
    _,_,_,upper=libraries();lib=D.Library((upper,));path=ROOT/'scoped_library.json';path.write_text(json.dumps(lib.to_data(),indent=2))
    bounds=[]
    for size in (2,20):
        c=upper_source(19,size,('NewSet','newBinder'),'new wrapper')
        with patch.dict(os.environ,{'PSOLVE_DEFINITION_LIBRARY':str(path.resolve()),'PSOLVE_AGENDA_PLANNING':'1'}):
            TO.OBLIGATIONS.clear();TO.DERIVED.clear();TO._SEEN.clear()
            red=TO.SetReduction(c.set_name,c.domain,c.body);decision=red.decide({});ev=list(TO.OBLIGATIONS)
        oracle=next((xs for xs in itertools.combinations(range(1,20),size) if T.fast(c.body)({'NewSet':frozenset(xs)})),None)
        assert decision==(oracle is not None) and any(e.get('plan_actions',0)>0 for e in ev),ev
        bounds.append(dict(context=c.to_data(),decision=decision,oracle=oracle,evidence=ev))
    print(json.dumps(dict(fixture_sha256=digest,cases=rows,bounds=bounds),indent=2))
if __name__=='__main__':main()
